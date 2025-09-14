from fastapi import Request
from pymongo.database import Database

def get_db(request: Request) -> Database:
    """
    Returns the MongoDB database client.

    This function is a FastAPI dependency that provides the database connection
    to the route handlers. It retrieves the database client from the application's
    state, which is set up on application startup.
    """
    return request.app.mongodb

def get_es(request: Request):
    """
    Returns the MongoDB database client.

    This function is a FastAPI dependency that provides the database connection
    to the route handlers. It retrieves the database client from the application's
    state, which is set up on application startup.
    """
    print("SDADSADSADSA")
    print(request.app.es_client)
    return request.app.es_client
