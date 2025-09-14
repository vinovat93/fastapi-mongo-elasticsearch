"""
CRUD operations for the User model.
"""

from typing import List, Dict, Any

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from app.models.user import User, PyObjectId
import logging
logger = logging.getLogger("uvicorn.error")

class UserCRUD:
    def __init__(self, db: AsyncIOMotorClient):
        self.collection = db.get_collection("users")

    async def create(self, user: User) -> Dict[str, Any]:
        """Creates a new user in the database."""
        result = await self.collection.insert_one(user.model_dump(by_alias=True, exclude_none=True))
        created_user = await self.collection.find_one({"_id": result.inserted_id})
        return created_user

    async def get_all(self) -> List[Dict[str, Any]]:
        """Retrieves all users from the database."""
        users = await self.collection.find().to_list(1000)
        return users

    async def get_by_id(self, user_id: str) -> Dict[str, Any]:
        """Retrieves a single user by their ID."""
        try:
            object_id = ObjectId(user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid ObjectId format."
            )

        if (user := await self.collection.find_one({"_id": object_id})) is not None:
            return user
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with ID {user_id} not found")

    async def update(self, user_id: str, user_update: User) -> Dict[str, Any]:
        """Updates an existing user by their ID."""
        try:
            object_id = ObjectId(user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid ObjectId format."
            )

        user_data = user_update.model_dump(by_alias=True, exclude_none=True)
        if len(user_data) >= 1:
            update_result = await self.collection.update_one(
                {"_id": object_id}, {"$set": user_data}
            )
            if update_result.modified_count == 1:
                if (updated_user := await self.collection.find_one({"_id": object_id})) is not None:
                    return updated_user
        if (existing_user := await self.collection.find_one({"_id": object_id})) is not None:
            return existing_user
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with ID {user_id} not found")

    async def delete(self, user_id: str) -> None:
        """Deletes a user by their ID."""
        try:
            object_id = ObjectId(user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid ObjectId format."
            )

        delete_result = await self.collection.delete_one({"_id": object_id})
        if delete_result.deleted_count == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with ID {user_id} not found")
