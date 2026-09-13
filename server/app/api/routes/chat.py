import time
from collections.abc import AsyncGenerator

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from app.core.di import get_doc_store, get_inventory_indexer, get_llm_registry
from app.rag.pipeline import run_retrieval
from app.schemas.chat import ChatRequest
from app.utils.sse import format_sse

router = APIRouter(tags=["chat"])

NO_CONTEXT_REPLY = "I don't know. Nothing in the connected sources or inventory matches that question."


def build_context_block(contexts: list[dict], limit: int = 5) -> str:
    """Numbered, titled snippets so the model can cite [1], [2] and the user can trace them."""
    lines = [
        "Answer using the numbered context below when it is relevant. "
        "Cite the number in square brackets after any fact you take from it. "
        "If the context does not contain the answer, say so instead of guessing.",
        "",
    ]
    for i, c in enumerate(contexts[:limit], 1):
        origin = c.get("source", "document")
        lines.append(f"[{i}] ({origin}: {c.get('title', '')}) {c['snippet']}")
    return "\n".join(lines) + "\n"


@router.post("/chat")
async def chat_endpoint(request: Request, body: ChatRequest) -> StreamingResponse:
    app = request.app
    llm_registry = get_llm_registry(app)
    doc_store = get_doc_store(app)
    indexer = get_inventory_indexer(app)

    async def event_stream() -> AsyncGenerator[bytes, None]:
        t0 = time.perf_counter()

        # 1) Retrieval phase metrics
        yield format_sse({"type": "retrieval_start", "payload": {"started_at_ms": 0.0}})
        retrieval = await run_retrieval(doc_store, body, indexer=indexer)
        yield format_sse({
            "type": "retrieval_end",
            "payload": {
                "contexts": retrieval.contexts,
                "metrics": retrieval.metrics.model_dump(),
            },
        })

        # 2) Stream generation
        stream_start_ms = (time.perf_counter() - t0) * 1000.0
        yield format_sse({"type": "stream_start", "payload": {"started_at_ms": stream_start_ms}})

        # Build messages with injected context
        system_prefix = (body.agent_prompt + "\n\n") if body.agent_prompt else ""
        if retrieval.contexts:
            system_prefix += build_context_block(retrieval.contexts)

        messages = []
        if system_prefix:
            messages.append({"role": "system", "content": system_prefix})
        messages.extend([m.model_dump() for m in body.messages])

        client = llm_registry.resolve(body.model)

        has_context = retrieval.has_relevant_context
        # If RAG-only and no context, short-circuit
        if body.rag_only and not has_context:
            yield format_sse({"type": "token", "payload": NO_CONTEXT_REPLY})
            yield format_sse({"type": "stream_end", "payload": {}})
            yield format_sse({
                "type": "metrics",
                "payload": {"retrieval": retrieval.metrics.model_dump(), "stream": {}, "final_processing_ms": 0.0},
            })
            yield b"event: done\n\n"
            return

        async for chunk in client.astream(messages=messages, model=body.model, temperature=body.temperature):
            if await request.is_disconnected():
                break
            yield format_sse({"type": "token", "payload": chunk})

        stream_end_ms = (time.perf_counter() - t0) * 1000.0
        yield format_sse({"type": "stream_end", "payload": {"ended_at_ms": stream_end_ms}})

        # 3) Final metrics envelope
        yield format_sse({
            "type": "metrics",
            "payload": {
                "retrieval": retrieval.metrics.model_dump(),
                "stream": {"started_at_ms": stream_start_ms, "ended_at_ms": stream_end_ms},
                "final_processing_ms": 0.0,
            },
        })

        # Signal end of stream
        yield b"event: done\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


