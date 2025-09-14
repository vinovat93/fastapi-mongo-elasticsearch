"""
API Endpoints for items.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import ValidationError

from app.models.item import ItemModel, ItemUpdate
from app.crud.items import ItemCRUD
from motor.motor_asyncio import AsyncIOMotorClient

# This is a placeholder dependency.
# In a real app, you would initialize and yield a database client.
async def get_db():
    return AsyncIOMotorClient()

router = APIRouter()

@router.post("/", response_model=ItemModel, status_code=status.HTTP_201_CREATED)
async def create_item(item: ItemModel, db: AsyncIOMotorClient = Depends(get_db)):
    """Create a new item."""
    crud = ItemCRUD(db)
    new_item = await crud.create(item)
    return new_item

@router.get("/", response_model=List[ItemModel])
async def get_all_items(db: AsyncIOMotorClient = Depends(get_db)):
    """Retrieve all items."""
    crud = ItemCRUD(db)
    items = await crud.get_all()
    return items

@router.get("/{item_id}", response_model=ItemModel)
async def get_item(item_id: str, db: AsyncIOMotorClient = Depends(get_db)):
    """Retrieve a single item by ID."""
    crud = ItemCRUD(db)
    item = await crud.get_by_id(item_id)
    return item

@router.put("/{item_id}", response_model=ItemModel)
async def update_item(item_id: str, item_update: ItemUpdate, db: AsyncIOMotorClient = Depends(get_db)):
    """Update an item by ID."""
    try:
        updated_item = await ItemCRUD(db).update(item_id, item_update)
        return updated_item
    except HTTPException:
        raise
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=e.errors())

@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: str, db: AsyncIOMotorClient = Depends(get_db)):
    """Delete an item by ID."""
    await ItemCRUD(db).delete(item_id)
    return {"message": "Item deleted successfully"}
