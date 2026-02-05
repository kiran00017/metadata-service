from fastapi import FastAPI
from router.datasets import router as dataset_router
from router.search import router as search_router
from router.lineage import router as lineage_router

app = FastAPI()

app.include_router(dataset_router)
app.include_router(search_router)
app.include_router(lineage_router)
