"""Session-scoped, synthetic-only console routes. Caller holds the shared state lock."""
import secrets

import numpy as np
from fastapi import APIRouter, Header, HTTPException

from backend.api import lock, read, runs
from backend.recommend import Engine, Feedback, Settings, demo_catalog

router = APIRouter(prefix="/api/recommendations")


class Submission(Feedback):
    run_id: str


def clear(token: str) -> None:
    runs.pop(token, None)


def get(token: str) -> tuple[str, Engine]:
    read(token)
    if token not in runs:
        raise HTTPException(409, "Initialize recommendations for this conversation")
    return runs[token]


def snapshot(token: str, select=False) -> dict:
    sid, e = get(token)
    scores = e.scores()
    ranked = np.flatnonzero(e.available)
    ranked = ranked[np.argsort(-scores[ranked], kind="stable")]
    def card(i):
        p = e.cat.rows[i]
        parts = {k:float(v[i]) for k,v in e.parts.items()}
        parts.update(popularity=e.cat.pop[i], trend=e.cat.trend[i], base=float(e.base[i]),
                     adaptation=float(scores[i]-e.base[i]))
        return dict(id=p["id"], title=p["title"], price=p["simulated_price_minor"],
                    tags=p["interests"], simulated=True, scenario=e.cat.scenarios[i],
                    score=float(scores[i]), parts=parts)
    if select:
        e.choose()
    empty = None
    if not len(ranked):
        empty = dict(code="exhausted" if e.valid.any() else "infeasible", counts=dict(e.blocked),
                     suggestions=["Review budget, date, exclusions or ambiguous details. No filters were relaxed."]
                     if not e.valid.any() else ["Reset to review previously shown families."])
    m = e.model
    return dict(run_id=sid, config=e.cfg, next=card(e.pending) if e.pending is not None else None,
                remaining=len(ranked), ranked=[card(i) for i in ranked[:20]], empty=empty,
                weights=dict(zip(e.names,m.weights().tolist())), evidence=dict(zip(e.names,m.evidence.tolist())),
                history=e.events)


@router.post("/init")
def initialize(settings: Settings, x_session: str = Header()):
    with lock:
        s = read(x_session)
        runs[x_session] = secrets.token_hex(12), Engine(demo_catalog(),s,settings)
        return snapshot(x_session, True)


@router.get("/next")
def next_card(x_session: str = Header()):
    with lock:
        return snapshot(x_session, True)


@router.get("/state")
def state(x_session: str = Header()):
    with lock:
        return snapshot(x_session)


@router.get("/ranked")
def ranked(x_session: str = Header()):
    with lock:
        return snapshot(x_session)["ranked"]


@router.post("/swipe")
def swipe(body: Submission, x_session: str = Header()):
    with lock:
        sid, e = get(x_session)
        if sid != body.run_id:
            raise HTTPException(409, "Wrong recommendation run")
        try:
            e.record(Feedback(**body.model_dump(exclude={"run_id"})),sid)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        return snapshot(x_session, True)


@router.post("/reset")
def reset(x_session: str = Header()):
    with lock:
        read(x_session)
        clear(x_session)
        return {"reset": True}
