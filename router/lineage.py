from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.datasets import Dataset
from models.lineage import Lineage
from schemas.lineage import LineageCreate, LineageResponse
from sqlalchemy.orm import Session
from models.lineage import Lineage

router = APIRouter(prefix="/lineage", tags=["Lineage"])

def has_path(db: Session, start_id: int, target_id: int) -> bool:
    """
    Returns True if there is a path from start_id → target_id
    """
    stack = [start_id]
    visited = set()

    while stack:
        current = stack.pop()
        if current == target_id:
            return True

        if current in visited:
            continue

        visited.add(current)

        children = db.query(Lineage.downstream_dataset_id).filter(
            Lineage.upstream_dataset_id == current
        ).all()

        for (child_id,) in children:
            stack.append(child_id)

    return False

@router.post("/")
def create_lineage(
    payload: LineageCreate,
    db: Session = Depends(get_db)
):
    upstream = db.query(Dataset).filter(
        Dataset.fqn == payload.upstream_fqn
    ).first()

    downstream = db.query(Dataset).filter(
        Dataset.fqn == payload.downstream_fqn
    ).first()

    if not upstream or not downstream:
        raise HTTPException(
            status_code=404,
            detail="Upstream or downstream dataset not found"
        )

    # Prevent self-loop
    if upstream.id == downstream.id:
        raise HTTPException(
            status_code=400,
            detail="Dataset cannot be upstream and downstream of itself"
        )

    # Cycle detection
    if has_path(db, downstream.id, upstream.id):
        raise HTTPException(
            status_code=400,
            detail="Invalid lineage: cycle detected"
        )

    lineage = Lineage(
        upstream_dataset_id=upstream.id,
        downstream_dataset_id=downstream.id
    )

    db.add(lineage)
    db.commit()

    return {"message": "Lineage created successfully"}

@router.get("/datasets/{fqn}", response_model=LineageResponse)
def get_dataset_lineage(
    fqn: str,
    db: Session = Depends(get_db)
):
    dataset = db.query(Dataset).filter(Dataset.fqn == fqn).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    upstream = db.query(Dataset.fqn).join(
        Lineage,
        Lineage.upstream_dataset_id == Dataset.id
    ).filter(
        Lineage.downstream_dataset_id == dataset.id
    ).all()

    downstream = db.query(Dataset.fqn).join(
        Lineage,
        Lineage.downstream_dataset_id == Dataset.id
    ).filter(
        Lineage.upstream_dataset_id == dataset.id
    ).all()

    return LineageResponse(
        upstream=[f[0] for f in upstream],
        downstream=[f[0] for f in downstream]
    )
