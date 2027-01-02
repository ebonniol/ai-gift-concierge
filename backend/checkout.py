"""Simulated fulfillment only. Gift notes never leave the browser."""
from contextlib import nullcontext
from datetime import date, datetime
from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Header, HTTPException

from backend import guest
from backend.api import lock, read
from backend.recommend import demo_catalog, feasible, Profile
from backend.recommend_api import Pick, current
from backend.storage import now

router = APIRouter(prefix="/api/checkout")


class Order(Pick):
    fulfillment: Literal["delivery","pickup"]


def review(body, token, db, selected=True):
    e = current(token,body)
    state = read(token).model_copy(deep=True)
    rid = guest.guest_id(token).recipient
    if not e.finished or (selected and e.selected != body.product_id) or not any(
        row["id"]==body.product_id for row in e.finished["items"]
    ):
        raise HTTPException(409,"Select a current gift")
    p = next((x for x in demo_catalog().rows if x["id"]==body.product_id),None)
    prior = []
    today = date.today()
    if db:
        settings = db.get("shoppers",guest.owner())
        if not settings["memory"]:
            raise HTTPException(409,"Memory paused")
        today = datetime.now(ZoneInfo(settings["zone"])).date()
        prior = db.list("gifts",rid)
    state.today = max(state.today,today)
    profile = Profile(gifts=[g["product_id"] or g["description"] for g in prior if g["status"]=="given"])
    if not p or feasible(p,state,profile):
        raise HTTPException(409,"Gift no longer feasible")
    # Demo assumption: an in-stock listing can be picked up today.
    options = ["pickup"]
    if p.get("delivery_days_simulated") is not None:
        options.append("delivery")
    return dict(product_id=p["id"],title=p["title"],price=p["simulated_price_minor"],
                days=p.get("delivery_days_simulated"),options=options,occasion=state.request.occasion.kind,
                day=today.isoformat())


def scope(token):
    return guest.transaction() if guest.guest_id(token).recipient else nullcontext()


@router.post("/review")
def preview(body: Pick, x_session: str = Header()):
    with lock, scope(x_session) as db:
        return review(body,x_session,db)


def record(db, rid, body, info, status, method=None):
    request_id = body.run_id+"-"+body.product_id
    old = next((g for g in db.list("gifts",rid) if g["request_id"]==request_id),None)
    if old:
        if old["product_id"]!=body.product_id:
            raise HTTPException(409,"Gift changed")
        if status=="saved" or old["status"]=="planned":
            return old
        if old["status"] not in ("saved","selected"):
            raise HTTPException(409,"Gift already resolved")
        return db.update("gifts",old["id"],dict(status=status,modified=now(),day=info["day"],
            notes="Simulated "+method))
    return db.insert("gifts",dict(recipient=rid,request_id=request_id,product_id=body.product_id,
        description=info["title"],occasion=info["occasion"],day=info["day"],status=status,
        notes="Simulated "+method if method else None,created=now(),modified=now()))


@router.post("/idea")
def idea(body: Pick,x_session: str = Header()):
    with lock, scope(x_session) as db:
        if db is None:
            raise HTTPException(409,"Choose a saved profile")
        info = review(body,x_session,db,False)
        return record(db,guest.guest_id(x_session).recipient,body,info,"saved")


@router.post("/confirm")
def confirm(body: Order,x_session: str = Header()):
    with lock:
        link = guest.guest_id(x_session)
        previous = link.receipts.get(body.run_id)
        if previous:
            if previous[0] != body:
                raise HTTPException(409,"Run already completed")
            return previous[1]
        with scope(x_session) as db:
            info = review(body,x_session,db)
            if body.fulfillment not in info["options"]:
                raise HTTPException(409,"Unavailable fulfillment")
            if db:
                record(db,link.recipient,body,info,"planned",body.fulfillment)
            result = dict(simulated=True,status="planned",persistent=bool(db),
                          fulfillment=body.fulfillment,title=info["title"],price=info["price"])
        link.receipts[body.run_id] = (body,result)
        return result
