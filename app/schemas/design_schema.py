from pydantic import BaseModel
from typing import List

class DesignResponse(BaseModel):
    intent: str
    requirements: List[str]
    domain_entities: List[str]
    domain_invariants: List[str]
    technical_constraints: List[str]
    search_queries: List[str]