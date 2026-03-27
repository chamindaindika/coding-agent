from functools import lru_cache
from app.core.config import Settings
from app.infrastructure.llm_client import LLMClient
from app.infrastructure.vector_db_client import VectorDbClient
from app.skills.skill_registry import SkillRegistry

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
def get_llm_client() -> LLMClient:
    return LLMClient()

# ----------------------------------------
# Vector DB Client
# ----------------------------------------
@lru_cache
def get_vector_db() -> VectorDbClient:
    settings = get_settings()
    return VectorDbClient(
        host=settings.vector_db_host,
        port=settings.vector_db_port,
        collection_name=settings.vector_db_collection,
    )

# ----------------------------------------
# Skill Registry
# ----------------------------------------
@lru_cache
def get_skill_registry() -> SkillRegistry:
    llm_client = get_llm_client()
    vector_db = get_vector_db()
    return SkillRegistry(llm_client, vector_db)