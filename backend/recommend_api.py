"""Session-scoped, synthetic-only console routes. Caller holds the shared state lock."""
import secrets
from backend import guest

import numpy as np
from fastapi import APIRouter, Header, HTTPException

from backend.api import lock, read, runs
from backend.conversation import Model
from backend.recommend import Feedback, demo_catalog, feasible
from backend.shortlist import Config, Discovery, Optimization

router = APIRouter(prefix="/api/recommendations")


class Submission(Feedback):
    run_id: str
    revision: int | None = None


def clear(token: str) -> None:
    runs.pop(token, None)


def get(token: str) -> tuple[str, Discovery]:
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
    if select and e.finished is None:
        e.choose()
    empty = None
    if not len(ranked):
        empty = dict(code="exhausted" if e.valid.any() else "infeasible", counts=dict(e.blocked),
                     suggestions=["Review budget, date, exclusions or ambiguous details. No filters were relaxed."]
                     if not e.valid.any() else ["Reset to review previously shown families."])
    m = e.model
    return dict(memory=getattr(e,"memory_vector",{}),run_id=sid, config=e.cfg, next=card(e.pending) if e.pending is not None and e.finished is None else None,
                remaining=len(ranked), ranked=[card(i) for i in ranked[:20]], empty=empty,
                weights=dict(zip(e.names,m.weights().tolist())), evidence=dict(zip(e.names,m.evidence.tolist())),
                history=e.events,revision=e.revision,status=e.status(),shortlist=e.finished,
                selected=e.selected,decisions=e.decision_log)


@router.post("/init")
def initialize(settings: Config, x_session: str = Header()):
    with lock:
        s = read(x_session)
        runs[x_session] = secrets.token_hex(12), guest.build(demo_catalog(),s,settings,x_session)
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
        if (sid != body.run_id or (body.revision is None and e.decision_log)
                or (body.revision is not None and body.revision != e.revision)):
            raise HTTPException(409, "Wrong recommendation run")
        try:
            e.record(Feedback(**body.model_dump(exclude={"run_id","revision"})),sid)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        return snapshot(x_session, True)


class Revision(Model):
    run_id: str
    revision: int


@router.post("/reset")
def reset(body: Revision | dict | None = None, x_session: str = Header()):
    with lock:
        read(x_session)
        if isinstance(body,Revision):
            current(x_session,body)
        elif body or (x_session in runs and get(x_session)[1].decision_log):
            raise HTTPException(409,"Refresh the current run before resetting")
        clear(x_session)
        return {"reset": True}


class Finish(Revision):
    options: Optimization = Optimization(method='mmr')


class Pick(Revision):
    product_id: str


def current(token: str, body: Revision) -> Discovery:
    sid,e = get(token)
    if sid != body.run_id or e.revision != body.revision:
        raise HTTPException(409,"Stale recommendation state")
    return e


@router.get("/status")
def stopping_status(x_session: str = Header()):
    with lock:
        sid,e = get(x_session)
        return dict(run_id=sid,revision=e.revision,**e.status())


@router.post("/finish")
def finish(body: Finish, x_session: str = Header()):
    with lock:
        e = current(x_session,body)
        e.finish(body.options)
        return snapshot(x_session)


@router.post("/shortlist")
def accept_stop(body: Finish, x_session: str = Header()):
    with lock:
        e = current(x_session,body)
        if not e.status()["recommended"]:
            raise HTTPException(409,"Use manual finish before the suggested stop")
        e.finish(body.options,manual=False)
        return snapshot(x_session)


@router.post("/continue")
def resume(body: Revision, x_session: str = Header()):
    with lock:
        e = current(x_session,body)
        if e.finished is None or not e.available.any():
            raise HTTPException(409,"No paused exploration to resume")
        e.finished = e.selected = None
        e.log("continue",None)
        return snapshot(x_session,True)


@router.post("/select")
def select_gift(body: Pick, x_session: str = Header()):
    with lock:
        e = current(x_session,body)
        if not e.finished or body.product_id not in {p["id"] for p in e.finished["items"]}:
            raise HTTPException(409,"Product is not on the current shortlist")
        item = next(p for p in e.cat.rows if p["id"]==body.product_id)
        if feasible(item,read(x_session),e.profile):
            raise HTTPException(409,"Product no longer feasible")
        e.selected = body.product_id
        e.log("select",body.product_id)
        return snapshot(x_session)
