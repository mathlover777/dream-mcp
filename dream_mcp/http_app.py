import asyncio
import time
from typing import Any, Dict, List

from fastapi import FastAPI, Query
from sse_starlette.sse import EventSourceResponse

from .db import dreams_collection
from .models import DreamCreate, DreamOut


app = FastAPI(title="dream-mcp", version="0.1.0")


def _serialize_dream(doc: Dict[str, Any]) -> DreamOut:
    return DreamOut(
        id=str(doc.get("_id")),
        text=doc.get("text", ""),
        created_at=int(doc.get("created_at", 0)),
    )


@app.post("/dreams", response_model=DreamOut)
async def http_create_dream(payload: DreamCreate) -> Dict[str, Any]:
    created_at = int(time.time())
    to_insert = {"text": payload.text, "created_at": created_at}
    result = await asyncio.to_thread(dreams_collection.insert_one, to_insert)
    doc = {"_id": result.inserted_id, **to_insert}
    return _serialize_dream(doc).model_dump()


@app.get("/dreams")
async def http_list_dreams(
    start_time: int = Query(..., description="Epoch seconds inclusive"),
    end_time: int = Query(..., description="Epoch seconds inclusive"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=200),
) -> Dict[str, Any]:
    query = {"created_at": {"$gte": int(start_time), "$lte": int(end_time)}}
    skip = (page - 1) * page_size

    def _fetch_docs() -> List[Dict[str, Any]]:
        cursor = (
            dreams_collection.find(query)
            .sort("created_at", -1)
            .skip(skip)
            .limit(page_size)
        )
        return list(cursor)

    docs: List[Dict[str, Any]] = await asyncio.to_thread(_fetch_docs)
    items = [_serialize_dream(d).model_dump() for d in docs]
    total = await asyncio.to_thread(dreams_collection.count_documents, query)
    total_pages = (total + page_size - 1) // page_size

    return {
        "items": items,
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "start_time": int(start_time),
        "end_time": int(end_time),
    }


@app.get("/mcp")
async def sse_keepalive():
    async def event_generator():
        while True:
            yield {"event": "keepalive", "data": "dream-mcp alive"}
            await asyncio.sleep(10)

    return EventSourceResponse(event_generator())


