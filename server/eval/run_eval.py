"""Retrieval evaluation harness.

    python eval/run_eval.py                       # hashing embedder, all modes
    python eval/run_eval.py --backend sentence-transformers
    python eval/run_eval.py --judge ollama:llama3.1   # also generate + judge answers

For every question in ``eval/questions.jsonl`` we index ``eval/corpus`` and
report, per retrieval mode (bm25 / dense / hybrid):

* recall@k  - fraction of questions whose relevant source appears in the top k
* MRR       - mean reciprocal rank of the first relevant source
* abstain   - for questions with no relevant source, did the retriever flag
              every hit as not relevant (so the assistant answers "I don't know")

With ``--judge`` the harness also asks the LLM to answer from the retrieved
context and checks (a) whether the expected keyword appears and (b) an
LLM-judge faithfulness verdict. Results are written to ``eval/results.md``.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.rag.embeddings import build_embedder  # noqa: E402
from app.rag.store.hybrid_store import HybridDocStore  # noqa: E402

CORPUS = ROOT / "eval" / "corpus"
QUESTIONS = ROOT / "eval" / "questions.jsonl"
RESULTS = ROOT / "eval" / "results.md"


def load_corpus() -> list[dict]:
    return [
        {"id": p.stem, "type": "text", "title": p.read_text().splitlines()[0].lstrip("# ").strip(),
         "content": p.read_text(), "meta": {"source": "document"}}
        for p in sorted(CORPUS.glob("*.md"))
    ]


def load_questions() -> list[dict]:
    return [json.loads(line) for line in QUESTIONS.read_text().splitlines() if line.strip()]


def evaluate_mode(store: HybridDocStore, questions: list[dict], mode: str, ks=(1, 3, 5)) -> dict:
    store.mode = mode
    recall = {k: [] for k in ks}
    rr, abstain, latencies = [], [], []
    for q in questions:
        t0 = time.perf_counter()
        hits = store.search(q["question"], top_k=max(ks)).hits
        latencies.append((time.perf_counter() - t0) * 1000)
        if not q["relevant"]:
            abstain.append(not any(h.relevant for h in hits))
            continue
        ranked_sources = []
        for h in hits:  # first occurrence of each source keeps its best rank
            if h.source_id not in ranked_sources:
                ranked_sources.append(h.source_id)
        first = next((i for i, s in enumerate(ranked_sources, 1) if s in q["relevant"]), None)
        rr.append(1.0 / first if first else 0.0)
        for k in ks:
            recall[k].append(any(s in q["relevant"] for s in ranked_sources[:k]))
    return {
        "mode": mode,
        **{f"recall@{k}": statistics.mean(v) for k, v in recall.items()},
        "mrr": statistics.mean(rr),
        "abstain_rate": statistics.mean(abstain) if abstain else float("nan"),
        "p50_ms": statistics.median(latencies),
        "n_answerable": len(rr),
        "n_unanswerable": len(abstain),
    }


async def judge_answers(store: HybridDocStore, questions: list[dict], model: str) -> dict:
    """Generate an answer from retrieved context and judge it with the same model."""
    from app.api.routes.chat import build_context_block
    from app.services.llm.registry import LLMRegistry

    client = LLMRegistry().resolve(model)
    store.mode = "hybrid"
    keyword_hits, faithful, n = 0, 0, 0
    rows = []
    for q in questions:
        if not q["relevant"]:
            continue
        contexts = [h.to_context() for h in store.search(q["question"], top_k=5).hits if h.relevant]
        system = build_context_block(contexts) + "\nAnswer in one or two sentences."
        answer = "".join([t async for t in client.astream(
            messages=[{"role": "system", "content": system}, {"role": "user", "content": q["question"]}],
            model=model, temperature=0.0)])
        kw_ok = all(k.lower() in answer.lower() for k in q["answer_keywords"])
        judge_prompt = (
            "You are grading whether an answer is supported by the provided context.\n"
            f"CONTEXT:\n{build_context_block(contexts)}\nQUESTION: {q['question']}\nANSWER: {answer}\n\n"
            "Reply with exactly one word: SUPPORTED if every claim in the answer is backed by the context, "
            "otherwise UNSUPPORTED."
        )
        verdict = "".join([t async for t in client.astream(
            messages=[{"role": "user", "content": judge_prompt}], model=model, temperature=0.0)])
        is_faithful = "UNSUPPORTED" not in verdict.upper()
        keyword_hits += kw_ok
        faithful += is_faithful
        n += 1
        rows.append({"id": q["id"], "keyword_match": kw_ok, "faithful": is_faithful, "answer": answer.strip()})
    return {"model": model, "n": n, "keyword_match_rate": keyword_hits / n, "faithfulness_rate": faithful / n,
            "rows": rows}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default=None, help="hashing | sentence-transformers | ollama")
    ap.add_argument("--judge", default=None, help="model id, e.g. ollama:llama3.1")
    args = ap.parse_args()

    embedder = build_embedder(args.backend)
    store = HybridDocStore(embedder)
    store.add_sources(load_corpus())
    questions = load_questions()

    table = [evaluate_mode(store, questions, m) for m in ("bm25", "dense", "hybrid")]
    lines = [f"## Retrieval — embedder `{embedder.name}`, {store.num_chunks} chunks from {len(load_corpus())} documents, "
             f"{len(questions)} questions", "",
             "| mode | recall@1 | recall@3 | recall@5 | MRR | abstain on unanswerable | p50 latency |",
             "|---|---|---|---|---|---|---|"]
    for r in table:
        lines.append(f"| {r['mode']} | {r['recall@1']:.2f} | {r['recall@3']:.2f} | {r['recall@5']:.2f} | "
                     f"{r['mrr']:.2f} | {r['abstain_rate']:.2f} | {r['p50_ms']:.1f} ms |")
    print("\n".join(lines))

    if args.judge:
        j = asyncio.run(judge_answers(store, questions, args.judge))
        lines += ["", f"## Generation — `{j['model']}`, hybrid retrieval, {j['n']} answerable questions", "",
                  f"- expected keyword present in answer: **{j['keyword_match_rate']:.2f}**",
                  f"- judged faithful to retrieved context: **{j['faithfulness_rate']:.2f}**", "",
                  "| id | keyword | faithful | answer |", "|---|---|---|---|"]
        for r in j["rows"]:
            lines.append(f"| {r['id']} | {'yes' if r['keyword_match'] else 'no'} | "
                         f"{'yes' if r['faithful'] else 'no'} | {r['answer'].replace('|', '/')[:160]} |")
        print("\n".join(lines[len(table) + 4:]))

    existing = RESULTS.read_text() if RESULTS.exists() else "# Evaluation results\n"
    marker = f"<!-- {embedder.name}{'+judge' if args.judge else ''} -->"
    block = marker + "\n" + "\n".join(lines) + "\n"
    if marker in existing:
        head, rest = existing.split(marker, 1)
        rest = rest.split("<!-- ", 1)[1] if "<!-- " in rest else ""
        existing = head + block + ("<!-- " + rest if rest else "")
    else:
        existing = existing.rstrip() + "\n\n" + block
    RESULTS.write_text(existing)


if __name__ == "__main__":
    main()
