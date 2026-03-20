from pydantic import BaseModel
from typing import List

class DevRequest(BaseModel):
    title: str
    description: str

class DevResponse(BaseModel):
    result: str