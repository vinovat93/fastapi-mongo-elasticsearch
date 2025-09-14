import logging
from typing import List
from fastapi import APIRouter, HTTPException, Depends, status, Body, Request
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import ValidationError
from app.models.user import UserCreate, UserUpdate, User
from app.crud.users import UserCRUD
from app.dependencies import get_db

router = APIRouter(
    prefix="/users",
    tags=["users"]
)
logger = logging.getLogger("uvicorn.error")

@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Create a new user."""
    try:
        user_crud = UserCRUD(db)

        new_user = await user_crud.create(user_data)
        logger.info(new_user)
        if not new_user:
            raise HTTPException(status_code=500, detail="Failed to create user")
        return new_user
    except ValidationError as e:
        logger.error(f"Validation error: {e.errors()}")
        raise HTTPException(status_code=400, detail=f"Validation error: {e.errors()}")
    except Exception as e:
        logger.error(f"Database error during user creation: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/", response_model=List[User])
async def read_users(db: AsyncIOMotorDatabase = Depends(get_db)):
    """Read all users."""
    user_crud = UserCRUD(db)
    users = await user_crud.get_all()
    return users


@router.get("/{user_id}", response_model=User)
async def read_user(user_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Read a single user by ID."""
    user_crud = UserCRUD(db)
    user = await user_crud.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{user_id}", response_model=User)
async def update_user(user_id: str, user_update: UserUpdate, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Update an existing user."""
    user_crud = UserCRUD(db)
    updated_user = await user_crud.update(user_id, user_update)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Delete a user."""
    user_crud = UserCRUD(db)
    result = await user_crud.delete(user_id)
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}
