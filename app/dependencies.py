from functools import lru_cache
from app.core.config import Settings
from app.infrastructure.llm_client import LLMClient
from app.infrastructure.vector_db_client import VectorDbClient

# ----------------------------------------
# Settings (Singleton)
# ----------------------------------------
@lru_cache
def get_settings() -> Settings:
    return Settings()

# ----------------------------------------
# LLM Client
# ----------------------------------------
@lru_cache
def get_llm_client():
    return LLMClient()

# ----------------------------------------
# Vector DB Client
# ----------------------------------------
@lru_cache
def get_vector_db():
    settings = get_settings()
    return VectorDbClient(
        host=settings.vector_db_host,
        port=settings.vector_db_port,
        collection_name=settings.vector_db_collection,
    )