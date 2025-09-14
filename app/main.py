import os
import motor
from fastapi import FastAPI
from .api import router
from .core.config import api_settings, mongo_settings, elasticsearch_settings
from elasticsearch import Elasticsearch

app = FastAPI(title=api_settings.title)


# Database connection
@app.on_event("startup")
async def startup_db_client():
    app.mongodb_client = motor.motor_asyncio.AsyncIOMotorClient(mongo_settings.uri)
    app.mongodb = app.mongodb_client[mongo_settings.database]


@app.on_event("shutdown")
async def shutdown_db_client():
    app.mongodb_client.close()


def get_db():
    return app.mongodb

app.include_router(router.api_router)


@app.get("/")
def read_root():
    return {"Hello": "World"}