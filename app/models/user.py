"""
Pydantic models for the User endpoint.
"""

from typing import Optional
from fastapi import Depends
from pydantic import BaseModel, Field, ConfigDict,model_validator
from bson import ObjectId
import logging,json
from app.dependencies import get_es
from app.core.config import ElasticsearchSettings, elasticsearch_settings
from elasticsearch import Elasticsearch

logger = logging.getLogger("uvicorn.error")



# Pydantic model for a BSON ObjectId to handle serialization
class PyObjectId(ObjectId):

    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v, info):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)


class User(BaseModel):
    """
    Pydantic model for a user.
    """
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    name: str
    email: str
    password: str
    description: Optional[str] = None

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
        populate_by_name=True,
    )

    @model_validator(mode='after')
    def sync_on_change(self) -> 'User':
        """
        This method is triggered every time the model is created or updated.

        The 'mode=after' setting ensures this validator runs after all
        other field-level validations.
        """
        # Call the external function to perform the synchronization.
        # This method is triggered on both object creation and partial updates.
        #print("\nValidator triggered: sync_on_change")
        self.sync_to_es()

        # The validator must return the validated instance.
        return self

    def sync_to_es(self):

        es_client = Elasticsearch([elasticsearch_settings.host],headers={
            'accept': 'application/vnd.elasticsearch+json; compatible-with=8',
            'content-type': 'application/vnd.elasticsearch+json; compatible-with=8'
        })

        doc_to_sync = self.model_dump(exclude={'id','password'})

        # Use es_client.index() to either create or update the document
        # Elasticsearch will use the 'id' as the document's _id
        es_client.index(index='users', id=self.id, document=doc_to_sync)
        # print(f"User {self.id} synced with Elasticsearch.")

        return True

class UserCreate(BaseModel):
    """
    Pydantic model for updating a user.
    All fields are optional.
    """
    name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    description: Optional[str] = None

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
        populate_by_name=True,
    )


class UserUpdate(BaseModel):
    """
    Pydantic model for updating a user.
    All fields are optional.
    """
    name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
        populate_by_name=True,
    )
