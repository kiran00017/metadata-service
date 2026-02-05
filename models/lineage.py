from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from database import Base

class Lineage(Base):
    __tablename__ = "lineage"

    id = Column(Integer, primary_key=True)
    upstream_dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    downstream_dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "upstream_dataset_id",
            "downstream_dataset_id",
            name="uq_lineage_edge"
        ),
    )
