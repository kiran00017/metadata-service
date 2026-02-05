from sqlalchemy import Column, Integer, String
from database import Base

class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)
    fqn = Column(String(255), unique=True, nullable=False, index=True)
    connection_name = Column(String(100), nullable=False)
    database_name = Column(String(100), nullable=False)
    schema_name = Column(String(100), nullable=False)
    table_name = Column(String(100), nullable=False)
    source_type = Column(String(50), nullable=False)
