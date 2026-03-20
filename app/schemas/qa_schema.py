from pydantic import BaseModel
from typing import List

class QaRequest(BaseModel):
    title: str
    description: str

class QaResponse(BaseModel):
    result: str