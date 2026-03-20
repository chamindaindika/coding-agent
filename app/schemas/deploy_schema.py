from pydantic import BaseModel
from typing import List

class DeployRequest(BaseModel):
    title: str
    description: str

class DeployResponse(BaseModel):
    result: str