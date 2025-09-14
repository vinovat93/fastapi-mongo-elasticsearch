"""
Pydantic models for the Item endpoint.
"""

from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from bson import ObjectId


# Pydantic model for a BSON ObjectId to handle serialization
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)


class ItemModel(BaseModel):
    """
    Pydantic model for an item.
    """
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    name: str
    description: Optional[str] = None
    price: float
    tax: Optional[float] = None

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
        populate_by_name=True,
    )


class ItemUpdate(BaseModel):
    """
    Pydantic model for updating an item.
    All fields are optional.
    """
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    tax: Optional[float] = None

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
        populate_by_name=True,
    )
