import uuid

from fastapi import APIRouter, Request

from app.schemas.source import CreateSourceRequest

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get("")
async def list_sources(request: Request):
    store = request.app.state.doc_store
    return {"sources": store.list_sources()}


@router.post("")
async def create_source(request: Request, body: CreateSourceRequest):
    store = request.app.state.doc_store
    source_id = str(uuid.uuid4())
    store.add_source({
        "id": source_id,
        "type": body.type,
        "title": body.title,
        "content": body.content,
        "meta": body.meta or {},
    })
    return {"id": source_id}


@router.delete("/{source_id}")
async def delete_source(request: Request, source_id: str):
    store = request.app.state.doc_store
    store.delete_source(source_id)
    return {"ok": True}



