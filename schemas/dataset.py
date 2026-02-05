from pydantic import BaseModel
from typing import List

class ColumnCreate(BaseModel):
    name: str
    data_type: str

class DatasetCreate(BaseModel):
    fqn: str
    source_type: str
    columns: List[ColumnCreate]

class DatasetResponse(BaseModel):
    fqn: str
    connection_name: str
    database_name: str
    schema_name: str
    table_name: str
    source_type: str

    class Config:
        from_attributes = True
