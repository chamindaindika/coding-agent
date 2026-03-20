from pydantic import BaseModel
from typing import Dict, List

class AnalysisResponse(BaseModel):
    intent: str
    bounded_context: str
    requirements: List[str]
    domain_aggregates: List[str]
    domain_invariants: List[str]
    technical_constraints: List[str]
    search_queries: List[str]

    confidence: float
    is_sufficient: bool