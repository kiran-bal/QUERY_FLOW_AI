# QueryFlow: streaming RAG chat with measured retrieval

A chat service that answers from your own documents and an inventory table, streams tokens over server-sent events, works with local (Ollama, LM Studio) or hosted (OpenAI, Anthropic, Mistral) models, and reports retrieval quality with an evaluation harness that runs in CI.

FastAPI backend, Next.js client, Docker Compose for both.

## Why it exists

Most RAG demos paste whatever the vector store returns into the prompt and hope. QueryFlow is built around three questions a production RAG system has to answer:

1. **Did we retrieve the right thing?** Hybrid BM25 + dense retrieval with reciprocal rank fusion, per-hit scores and ranks returned to the client, and an offline harness that reports recall@k and MRR.
2. **Should we answer at all?** Every hit carries a `relevant` flag; when nothing relevant is found the assistant says so instead of improvising. The harness measures this abstention rate on deliberately unanswerable questions.
3. **Is the answer grounded?** Retrieved context is numbered and the model is asked to cite it. An optional LLM-as-judge pass scores faithfulness.

## Architecture

```mermaid
flowchart LR
    subgraph client [Next.js client]
        UI[Chat UI] --- MT[Metrics timeline]
    end
    subgraph server [FastAPI]
        CH[/api/chat<br/>SSE stream/]
        SR[/api/sources/]
        INV[/api/inventory/]
        subgraph rag [Retrieval]
            CK[chunking<br/>120-word windows, 30 overlap]
            EM[embedder<br/>hashing / MiniLM / Ollama]
            BM[BM25]
            RRF[reciprocal rank fusion<br/>+ relevance flag]
        end
        REG[LLM registry<br/>openai · anthropic · mistral · ollama · lmstudio · echo]
        DB[(SQLite inventory)]
    end
    UI -->|messages, rag config| CH
    SR --> CK --> EM & BM
    INV --> DB -->|fingerprint-triggered reindex| CK
    CH --> RRF --> CH
    EM & BM --> RRF
    CH -->|numbered context + citations prompt| REG -->|tokens| CH -->|retrieval_start · retrieval_end · token · metrics| UI
```

**Request flow.** The last user message is scored against every chunk twice, lexically (BM25 with stopword removal) and semantically (cosine over normalised embeddings). The two rankings are fused with RRF (`k=60`), capped at two chunks per source so one long document cannot crowd out the rest, and each hit is flagged `relevant` when it has any lexical overlap or a dense similarity of at least 0.30. Relevant hits are rendered as a numbered context block; the model is instructed to cite `[n]` and to say when the context does not contain the answer. If `rag_only` is set and nothing is relevant, the request short-circuits with an "I don't know" reply and no model call.

**Inventory as a source.** Rows in the inventory table are indexed as small documents. The index is rebuilt only when the table's fingerprint (row count, latest timestamp, total quantity) changes, so a question like "how many WR-2210 do we have" is answered from the same retriever as the documents rather than by pasting the whole table into every prompt.

**Embedders.** `EMBEDDING_BACKEND=hashing` (default) hashes word and character n-grams into a 1024-d vector: no model download, deterministic, good enough to run the tests and the CI gate. `sentence-transformers` (MiniLM) or `ollama` (nomic-embed-text) give real semantic similarity.

**Streaming.** Each response is an SSE stream of typed events: `retrieval_start`, `retrieval_end` (with contexts, scores, ranks and timings), `token`, `stream_end`, and a final `metrics` envelope the client renders as a timeline.

## Retrieval evaluation

`server/eval/` holds a six-document synthetic knowledge base (returns, shipping, warranty, payments, inventory FAQ, account security) and 28 questions: 25 answerable (one needs two documents), 3 deliberately unanswerable. All corpus content is synthetic and written for this evaluation.

```bash
cd server
python eval/run_eval.py                                   # hashing embedder
python eval/run_eval.py --backend sentence-transformers   # MiniLM
python eval/run_eval.py --backend sentence-transformers --judge ollama:llama3.1
```

Results on this machine (Apple M5), from `server/eval/results.md`:

| embedder | mode | recall@1 | recall@3 | recall@5 | MRR | abstain on unanswerable | p50 latency |
|---|---|---|---|---|---|---|---|
| hashing | bm25 | 0.81 | 0.88 | 0.88 | 0.85 | 1.00 | 0.0 ms |
| hashing | dense | 0.81 | 0.96 | 1.00 | 0.89 | 1.00 | 0.1 ms |
| hashing | **hybrid** | 0.85 | 0.96 | 1.00 | 0.91 | 1.00 | 0.1 ms |
| MiniLM | bm25 | 0.81 | 0.88 | 0.88 | 0.85 | 1.00 | 0.0 ms |
| MiniLM | dense | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 7.9 ms |
| MiniLM | **hybrid** | 0.88 | 1.00 | 1.00 | 0.94 | 1.00 | 10.4 ms |

What the numbers say:

- **BM25 alone misses paraphrases.** "What instalment options do you offer?" shares no token with the passage about EMI, and "Does the guarantee cover dropping my phone in water?" never says "warranty". Those are the recall@3 misses.
- **Dense MiniLM is perfect on this corpus**, and hybrid is slightly below it at rank 1 because BM25's votes occasionally promote a lexical near-miss. Hybrid is still the default: on real inventories the exact-identifier queries (SKUs, part numbers) are where dense models fail and BM25 is exact, and this corpus has only two such questions.
- **Abstention is 1.00 in every mode** after stopword filtering. Before it, "what is the capital of Mongolia" matched every document containing "the", so the assistant never declined; that fix is the reason the BM25 rows read lower than an unfiltered run would.
- The corpus is small (7 chunks). The harness is the reusable part; drop your own documents into `eval/corpus/` and questions into `eval/questions.jsonl`.

### Generation quality

With `--judge ollama:llama3.1`, the harness makes the model answer each answerable question from the hybrid MiniLM retrieval, checks whether the expected fact appears, and asks the same model to judge whether every claim is supported by the context (26 questions, local llama3.1):

| expected fact present | judged faithful to context |
|---|---|
| 0.88 | 0.92 |

The failures are more informative than the averages, and all three are visible in `server/eval/results.md`:

- **Vocabulary gap the retriever bridged but the model did not.** "What instalment options do you offer?" retrieved the payments passage, which says *EMI*. The model replied that the context has no information about instalments. Retrieval was right; the answerer did not connect the two terms.
- **A reasoning slip the judge caught.** "Is there a discount for buying 100 of the same item?" The passage says orders over 50 units get 7 percent. The answer contained the right number but concluded "no". The keyword check passed; the faithfulness judge failed it. Both checks are needed.
- **Multi-document questions.** The one question that needs two passages (refund method and courier time) got the first half right and declared the second "not specified" because the per-source cap surfaced only returns-policy chunks. Raising `top_k` or reranking would address it; the harness makes that a measurable change rather than a guess.


CI fails the build if hybrid recall@3 with the hashing embedder drops below 0.90.

## Quick start

Prerequisites: Python 3.11+, Node 18+, and Ollama if you want local models.

```bash
# backend
cd server
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt            # add -r requirements-embeddings.txt for MiniLM
cp .env.example .env                       # optional: provider keys, embedding backend, login
python init_db.py                          # sample inventory
uvicorn app.main:app --reload --port 8000

# client
cd ../client
npm install
NEXT_PUBLIC_SERVER_URL=http://localhost:8000 npm run dev
```

Or everything at once:

```bash
docker compose up --build       # client on :3000, API on :8000, docs on :8000/docs
```

Default login is `kiran` / `jarvis`; set `QUERYFLOW_USERNAME`, `QUERYFLOW_PASSWORD` and `QUERYFLOW_JWT_SECRET` before exposing the API.

## Using the API

```bash
# add a source
curl -X POST localhost:8000/api/sources -H 'content-type: application/json' \
  -d '{"title": "Returns policy", "content": "Items can be returned within 30 days..."}'

# chat with retrieval, streamed
curl -N -X POST localhost:8000/api/chat -H 'content-type: application/json' \
  -d '{"messages": [{"role": "user", "content": "how long do I have to return something?"}],
       "model": "ollama:llama3.1", "rag": {"enabled": true, "top_k": 5}, "rag_only": true}'
```

The `retrieval_end` event carries each context's `score`, `relevant` flag and, under `metadata`, its BM25 and dense scores and ranks, so a client can show why a passage was chosen.

| Endpoint | Purpose |
|---|---|
| `POST /api/auth/login` | JWT login |
| `POST /api/chat` | streaming chat with optional retrieval |
| `GET/POST/DELETE /api/sources` | manage documents |
| `GET/POST/PUT/DELETE /api/inventory` | inventory CRUD, plus `/search/{query}` |
| `GET /api/models/*` | list configured and Ollama models |

## Tests

```bash
cd server && pytest -q      # 17 tests: chunking, BM25, embedder, hybrid store, chat route via TestClient
```

The chat-route tests drive the real SSE endpoint with the built-in echo model, so the retrieval → prompt → stream path is covered without a network.

## Project structure

```
server/
├── app/
│   ├── api/routes/        auth, chat (SSE), sources, inventory, models
│   ├── rag/               chunking, bm25, embeddings, inventory_index, pipeline
│   │   └── store/         hybrid_store: BM25 + dense + RRF
│   ├── services/llm/      one client per provider + registry
│   ├── database/          SQLAlchemy models (SQLite)
│   ├── core/              settings, dependency wiring
│   └── utils/             SSE formatting, timing
├── eval/                  corpus/, questions.jsonl, run_eval.py, results.md
├── tests/
└── Dockerfile
client/                    Next.js 14 + Tailwind: chat, inventory, settings, metrics timeline
docker-compose.yml
.github/workflows/ci.yml   ruff, pytest, retrieval gate, client build, docker build
```

## Limitations and next steps

- The index is in-memory and rebuilt on every write; fine for thousands of chunks, not millions. A pgvector or Qdrant backend would slot in behind the same `HybridDocStore` interface.
- No reranker. A cross-encoder over the fused top-20 is the obvious next quality step and the harness will show whether it pays for its latency.
- The judge uses the same model that answers; an independent judge model would reduce self-preference bias.
- Single-user auth and SQLite are deliberate: this is a reference implementation of the retrieval and evaluation loop, not a multi-tenant product.
