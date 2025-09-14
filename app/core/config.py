"""SETTINGS
Settings loaders using Pydantic BaseSettings classes (load from environment variables / dotenv file)
"""

import os
from pydantic_settings import BaseSettings

__all__ = ("api_settings", "mongo_settings", "elasticsearch_settings")


class BaseAppSettings(BaseSettings):
    """Base class for all application settings."""
    class Config:
        env_file = os.getenv("ENV_FILE", ".env")


class APISettings(BaseAppSettings):
    """API-specific settings."""
    title: str = "People API"
    host: str = "0.0.0.0"
    port: int = 5000
    log_level: str = "INFO"

    class Config(BaseAppSettings.Config):
        env_prefix = "API_"


class MongoSettings(BaseAppSettings):
    """MongoDB connection settings."""
    uri: str = "mongodb://mongo:27017/mydatabase"
    database: str = "fastapi-mongo-example"
    collection: str = "people"

    class Config(BaseAppSettings.Config):
        env_prefix = "MONGO_"


class ElasticsearchSettings(BaseAppSettings):
    """Elasticsearch connection settings."""
    host: str = "http://elasticsearch:9200"

    class Config(BaseAppSettings.Config):
        env_prefix = "ELASTICSEARCH_"


api_settings = APISettings()
mongo_settings = MongoSettings()
elasticsearch_settings = ElasticsearchSettings()
