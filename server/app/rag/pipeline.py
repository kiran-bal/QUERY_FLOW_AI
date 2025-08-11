import asyncio
import time
from typing import List, Dict, Any
from pydantic import BaseModel

from app.core.di import get_doc_store
from app.database.database import get_db
from app.database.models import InventoryItem


class RetrievalMetrics(BaseModel):
    started_at_ms: float
    duration_ms: float
    num_candidates: int
    num_selected: int


class RetrievalResult(BaseModel):
    contexts: List[Dict[str, Any]]
    metrics: RetrievalMetrics


async def run_retrieval(doc_store, request) -> RetrievalResult:
    """Run retrieval with both document store and inventory data"""
    t0 = time.perf_counter()
    
    contexts = []
    
    # Get inventory data if available
    try:
        from sqlalchemy.orm import Session
        db = next(get_db())
        inventory_items = db.query(InventoryItem).all()
        
        # Convert inventory items to context format
        for item in inventory_items:
            context = {
                "snippet": f"Item: {item.name} | Price: ₹{item.price} | Quantity: {item.quantity} | Category: {item.category or 'N/A'} | Description: {item.description or 'No description'} | SKU: {item.sku or 'N/A'}",
                "source": "inventory",
                "metadata": {
                    "id": item.id,
                    "name": item.name,
                    "price": item.price,
                    "quantity": item.quantity,
                    "category": item.category,
                    "sku": item.sku
                }
            }
            contexts.append(context)
    except Exception as e:
        print(f"Error fetching inventory data: {e}")
    
    # Add document store contexts if available
    if hasattr(doc_store, 'search') and callable(doc_store.search):
        try:
            doc_contexts = await doc_store.search(request.messages[-1].content, top_k=5)
            contexts.extend(doc_contexts)
        except Exception as e:
            print(f"Error searching document store: {e}")
    
    duration_ms = (time.perf_counter() - t0) * 1000.0
    
    return RetrievalResult(
        contexts=contexts,
        metrics=RetrievalMetrics(
            started_at_ms=0.0,
            duration_ms=duration_ms,
            num_candidates=len(contexts),
            num_selected=len(contexts)
        )
    )



