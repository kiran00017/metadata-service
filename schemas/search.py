from pydantic import BaseModel
from typing import List

class DatasetSearchResult(BaseModel):
    fqn: str
    source_type: str
    columns: List[str]

class SearchResponse(BaseModel):
    priority: int
    dataset: DatasetSearchResult
