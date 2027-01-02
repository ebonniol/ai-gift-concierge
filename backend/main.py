from fastapi import FastAPI
from pydantic import BaseModel

from backend.api import router
from backend.recommend_api import router as recommendations

from backend import guest
from backend.storage import default_repo
from backend.memory_api import router as memory
from backend.consult import router as consult
from backend.checkout import router as checkout

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.state.repo=default_repo()
app.middleware("http")(guest.boundary)
app.include_router(consult)
app.include_router(checkout)
app.include_router(memory)
app.include_router(router)
app.include_router(recommendations)


class Health(BaseModel):
    status: str


@app.get("/health")
def health() -> Health:
    return Health(status="ok")
