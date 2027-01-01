import secrets
from threading import RLock
from typing import Protocol

from fastapi import APIRouter, Header, HTTPException

from backend.shortlist import Discovery
from backend.conversation import ConversationMessage, ExtractionResult, ShoppingSession, turn

router = APIRouter(prefix="/api")


class Store(Protocol):
    def get(self, token: str) -> ShoppingSession | None: ...
    def put(self, token: str, session: ShoppingSession) -> None: ...


class Memory:
    def __init__(self):
        self.sessions: dict[str, ShoppingSession] = {}

    def get(self, token: str) -> ShoppingSession | None:
        return self.sessions.get(token)

    def put(self, token: str, session: ShoppingSession) -> None:
        self.sessions[token] = session


store: Store = Memory()
lock = RLock()
runs: dict[str, tuple[str, Discovery]] = {}


def read(token: str) -> ShoppingSession:
    state = store.get(token)
    if not state:
        raise HTTPException(404, "Unknown session")
    return state


def submit(state: ShoppingSession, body: ConversationMessage) -> ShoppingSession:
    if body.role != "user":
        raise HTTPException(422, "Shopper messages only")
    return turn(state, body)


@router.post("/sessions", status_code=201)
def create() -> dict[str, str]:
    token = secrets.token_urlsafe(32)
    with lock:
        store.put(token, ShoppingSession())
    return {"token": token}


@router.get("/session")
def retrieve(x_session: str = Header()) -> ShoppingSession:
    with lock:
        return read(x_session)


@router.post("/messages")
def message(body: ConversationMessage, x_session: str = Header()) -> ShoppingSession:
    with lock:
        state = submit(read(x_session), body)
        runs.pop(x_session, None)
        store.put(x_session, state)
        return state


@router.post("/extract")
def extract(body: ConversationMessage) -> ExtractionResult:
    result = submit(ShoppingSession(), body).result
    assert result is not None
    return result


@router.post("/reset")
def reset(x_session: str = Header()) -> ShoppingSession:
    with lock:
        read(x_session)
        state = ShoppingSession()
        runs.pop(x_session, None)
        store.put(x_session, state)
        return state
