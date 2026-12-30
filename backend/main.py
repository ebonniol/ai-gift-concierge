from fastapi import FastAPI
from pydantic import BaseModel

from backend.api import router

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(router)


class Health(BaseModel):
    status: str


@app.get("/health")
def health() -> Health:
    return Health(status="ok")
