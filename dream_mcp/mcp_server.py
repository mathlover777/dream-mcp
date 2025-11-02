import time
import asyncio
from typing import Any, Dict, List

from bson import ObjectId

from .db import dreams_collection
from .models import DreamOut

# fastmcp is used to expose MCP tools over stdio (and optionally SSE)
from fastmcp import FastMCP


mcp = FastMCP("dream-mcp", version="0.1.0")


def _serialize_dream(doc: Dict[str, Any]) -> DreamOut:
    return DreamOut(
        id=str(doc.get("_id")),
        text=doc.get("text", ""),
        created_at=int(doc.get("created_at", 0)),
    )


@mcp.tool("create_dream", description="Create a new dream entry with text and server timestamp.")
async def create_dream(text: str) -> Dict[str, Any]:
    created_at = int(time.time())
    to_insert = {"text": text, "created_at": created_at}
    result = await asyncio.to_thread(dreams_collection.insert_one, to_insert)
    doc = {"_id": result.inserted_id, **to_insert}
    dream = _serialize_dream(doc)
    return dream.model_dump()


@mcp.tool(
    "list_dreams",
    description="List dreams between start_time and end_time (epoch seconds) with pagination.",
)
async def list_dreams(
    start_time: int,
    end_time: int,
    page: int = 1,
    page_size: int = 10,
) -> Dict[str, Any]:
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 10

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


def main() -> None:
    # Run the MCP server over stdio
    mcp.run()


if __name__ == "__main__":
    main()

