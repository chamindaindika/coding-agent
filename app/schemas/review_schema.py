from pydantic import BaseModel
from typing import List

class ReviewRequest(BaseModel):
    title: str
    description: str

class ReviewResponse(BaseModel):
    result: str