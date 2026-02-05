from pydantic import BaseModel
from typing import List

class LineageCreate(BaseModel):
    upstream_fqn: str
    downstream_fqn: str

class LineageResponse(BaseModel):
    upstream: List[str]
    downstream: List[str]
