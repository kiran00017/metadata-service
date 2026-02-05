from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.datasets import Dataset
from models.columns import DatasetColumn
from schemas.dataset import DatasetCreate, DatasetResponse

router = APIRouter(prefix="/datasets", tags=["Datasets"])

def split_fqn(fqn: str):
    parts = fqn.split(".")
    if len(parts) != 4:
        raise ValueError("FQN must be in format connection.database.schema.table")
    return parts

@router.post("/", response_model=DatasetResponse)
def create_dataset(
    payload: DatasetCreate,
    db: Session = Depends(get_db)
):
    # Check duplicate FQN
    existing = db.query(Dataset).filter(Dataset.fqn == payload.fqn).first()
    if existing:
        raise HTTPException(status_code=400, detail="Dataset with this FQN already exists")

    try:
        connection, database, schema, table = split_fqn(payload.fqn)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Create dataset
    dataset = Dataset(
        fqn=payload.fqn,
        connection_name=connection,
        database_name=database,
        schema_name=schema,
        table_name=table,
        source_type=payload.source_type
    )

    db.add(dataset)
    db.commit()
    db.refresh(dataset)

    # Create columns
    for col in payload.columns:
        column = DatasetColumn(
            name=col.name,
            data_type=col.data_type,
            dataset_id=dataset.id
        )
        db.add(column)

    db.commit()

    return dataset
