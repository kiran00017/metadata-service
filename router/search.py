from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import get_db
from models.datasets import Dataset
from models.columns import DatasetColumn
from schemas.search import SearchResponse, DatasetSearchResult

router = APIRouter(prefix="/search", tags=["Search"])

def build_response(dataset: Dataset, priority: int):
    return SearchResponse(
        priority=priority,
        dataset=DatasetSearchResult(
            fqn=dataset.fqn,
            source_type=dataset.source_type,
            columns=[col.name for col in dataset.columns]
        )
    )

@router.get("/", response_model=list[SearchResponse])
def search_datasets(
    query: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    results = []
    seen_dataset_ids = set()

    # Priority 1: Table name
    datasets = db.query(Dataset).filter(
        Dataset.table_name.ilike(f"%{query}%")
    ).all()

    for ds in datasets:
        results.append(build_response(ds, 1))
        seen_dataset_ids.add(ds.id)

    # Priority 2: Column name
    column_matches = db.query(Dataset).join(DatasetColumn).filter(
        DatasetColumn.name.ilike(f"%{query}%")
    ).all()

    for ds in column_matches:
        if ds.id not in seen_dataset_ids:
            results.append(build_response(ds, 2))
            seen_dataset_ids.add(ds.id)

    # Priority 3: Schema name
    schema_matches = db.query(Dataset).filter(
        Dataset.schema_name.ilike(f"%{query}%")
    ).all()

    for ds in schema_matches:
        if ds.id not in seen_dataset_ids:
            results.append(build_response(ds, 3))
            seen_dataset_ids.add(ds.id)

    # Priority 4: Database name
    db_matches = db.query(Dataset).filter(
        Dataset.database_name.ilike(f"%{query}%")
    ).all()

    for ds in db_matches:
        if ds.id not in seen_dataset_ids:
            results.append(build_response(ds, 4))
            seen_dataset_ids.add(ds.id)

    return results
