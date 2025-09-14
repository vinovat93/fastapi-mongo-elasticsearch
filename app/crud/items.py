"""
CRUD operations for the Item model.
"""

from typing import List, Dict, Any

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorClient

from app.models.item import ItemModel, ItemUpdate


class ItemCRUD:
    def __init__(self, db: AsyncIOMotorClient):
        self.collection = db.get_collection("items")

    async def create(self, item: ItemModel) -> Dict[str, Any]:
        """Creates a new item in the database."""
        result = await self.collection.insert_one(item.model_dump(by_alias=True, exclude_none=True))
        created_item = await self.collection.find_one({"_id": result.inserted_id})
        return created_item

    async def get_all(self) -> List[Dict[str, Any]]:
        """Retrieves all items from the database."""
        items = await self.collection.find().to_list(1000)
        return items

    async def get_by_id(self, item_id: str) -> Dict[str, Any]:
        """Retrieves a single item by its ID."""
        if (item := await self.collection.find_one({"_id": item_id})) is not None:
            return item
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Item with ID {item_id} not found")

    async def update(self, item_id: str, item_update: ItemUpdate) -> Dict[str, Any]:
        """Updates an existing item by its ID."""
        item_data = item_update.model_dump(by_alias=True, exclude_none=True)
        if len(item_data) >= 1:
            update_result = await self.collection.update_one(
                {"_id": item_id}, {"$set": item_data}
            )
            if update_result.modified_count == 1:
                if (updated_item := await self.collection.find_one({"_id": item_id})) is not None:
                    return updated_item
        if (existing_item := await self.collection.find_one({"_id": item_id})) is not None:
            return existing_item
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Item with ID {item_id} not found")

    async def delete(self, item_id: str) -> None:
        """Deletes an item by its ID."""
        delete_result = await self.collection.delete_one({"_id": item_id})
        if delete_result.deleted_count == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Item with ID {item_id} not found")
