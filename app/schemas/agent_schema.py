from pydantic import BaseModel
from typing import List

class AgentRequest(BaseModel):
    title: str
    description: str

class AgentResponse(BaseModel):
    result: str