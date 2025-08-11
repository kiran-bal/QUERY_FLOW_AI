from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, field_validator
from datetime import datetime

from app.database.database import get_db
from app.database.models import InventoryItem

router = APIRouter(prefix="/inventory", tags=["inventory"])

# Pydantic models for request/response
class InventoryItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    quantity: int
    category: Optional[str] = None
    sku: Optional[str] = None

class InventoryItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    quantity: Optional[int] = None
    category: Optional[str] = None
    sku: Optional[str] = None

class InventoryItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    quantity: int
    category: Optional[str] = None
    sku: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @field_validator('created_at', 'updated_at', mode='before')
    @classmethod
    def validate_datetime(cls, v):
        if v is None:
            return None
        if isinstance(v, datetime):
            return v.isoformat()
        return v

    class Config:
        from_attributes = True

@router.get("/", response_model=List[InventoryItemResponse])
def get_inventory_items(db: Session = Depends(get_db)):
    """Get all inventory items"""
    items = db.query(InventoryItem).all()
    return items

@router.get("/{item_id}", response_model=InventoryItemResponse)
def get_inventory_item(item_id: int, db: Session = Depends(get_db)):
    """Get a specific inventory item"""
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.post("/", response_model=InventoryItemResponse)
def create_inventory_item(item: InventoryItemCreate, db: Session = Depends(get_db)):
    """Create a new inventory item"""
    # Check if SKU already exists
    if item.sku:
        existing_item = db.query(InventoryItem).filter(InventoryItem.sku == item.sku).first()
        if existing_item:
            raise HTTPException(status_code=400, detail="SKU already exists")
    
    db_item = InventoryItem(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.put("/{item_id}", response_model=InventoryItemResponse)
def update_inventory_item(item_id: int, item: InventoryItemUpdate, db: Session = Depends(get_db)):
    """Update an inventory item"""
    db_item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Check if SKU already exists (if being updated)
    if item.sku and item.sku != db_item.sku:
        existing_item = db.query(InventoryItem).filter(InventoryItem.sku == item.sku).first()
        if existing_item:
            raise HTTPException(status_code=400, detail="SKU already exists")
    
    # Update only provided fields
    update_data = item.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    db.commit()
    db.refresh(db_item)
    return db_item

@router.delete("/{item_id}")
def delete_inventory_item(item_id: int, db: Session = Depends(get_db)):
    """Delete an inventory item"""
    db_item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    db.delete(db_item)
    db.commit()
    return {"message": "Item deleted successfully"}

@router.get("/search/{query}")
def search_inventory_items(query: str, db: Session = Depends(get_db)):
    """Search inventory items by name or description"""
    items = db.query(InventoryItem).filter(
        (InventoryItem.name.contains(query)) | 
        (InventoryItem.description.contains(query)) |
        (InventoryItem.category.contains(query))
    ).all()
    return items
