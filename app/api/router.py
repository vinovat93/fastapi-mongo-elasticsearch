"""
Main router to include all API endpoints.
"""
from fastapi import APIRouter
from .endpoints import users, items

import logging
logger = logging.getLogger('uvicorn.error')
logger.info('GET /23132131232')

api_router = APIRouter()

api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(items.router, prefix="/items", tags=["items"])
