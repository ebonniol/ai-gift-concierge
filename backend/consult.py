"""Short-lived capability consultations. Never serialize the source shopping card."""
from contextlib import closing, contextmanager
from datetime import datetime, timedelta, timezone
import json
import re
import secrets

from fastapi import APIRouter, Header, HTTPException
from pydantic import Field, field_validator

from backend import guest
from backend.api import lock
from backend.conversation import Model
from backend.recommend_api import Revision, current
from backend.storage import digest, now, uid

router = APIRouter(prefix="/api/consult")
CAPABILITY = re.compile(r"[a-zA-Z0-9_-]{43}")
# Limit shopper text to a small public vocabulary. No names, amounts or contact fields.
WORDS = set(("which one would you choose pick prefer like love recommend give for a the gift "
             "any ideas thoughts please help me decide thanks thank your opinion favorite "
             "is best why what do think birthday celebration holiday surprise this these "
             "of looks most useful fun creative thoughtful special friend us and or").split())


class Invitation(Revision):
    days: int = Field(default=7, ge=1, le=30, strict=True)
    message: str | None = Field(None, max_length=160)

    @field_validator("message")
    @classmethod
    def safe(cls, value):
        if value and (not re.fullmatch(r"[a-zA-Z ,.!?]+", value) or
                      not set(re.findall("[a-z]+", value.lower())) <= WORDS):
            raise ValueError("Use a generic question")
        return value


class Vote(Model):
    choice: int = Field(ge=0, le=2, strict=True)
    comment: str | None = Field(None, max_length=240)

    @field_validator("comment")
    @classmethod
    def safe(cls, value):
        if value and (any(ch.isnumeric() or ord(ch)<32 for ch in value) or
                      re.search(r"[$€£@]|https?://", value, re.I)):
            raise ValueError("Leave out numbers and contact details")
        return value


@contextmanager
def transaction():
    with closing(guest.repository.get().connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        yield db


def manager(token):
    if not token and guest.active.get():
        return guest.owner()
    link = guest.guest_id(token)
    return link.owner or digest(token)


def owned(db, key):
    rows = db.execute("SELECT id,message,choices,created,expires,revoked FROM invitations "
                      "WHERE manager=? AND expires>? ORDER BY created DESC", (key, now()))
    return [dict(dict(row), choices=json.loads(row["choices"]), votes=[
        dict(v) for v in db.execute("SELECT choice,comment FROM votes WHERE invitation=? ORDER BY modified",
                                    (row["id"],))]) for row in rows]


def public_card(p):
    # Only the synthetic design index is needed for the shared photographic sprite.
    key = p["id"].removeprefix("synthetic:")
    if key.startswith("design-"):
        group, variant = map(int, key.split("-")[1:])
        tile = group*5 + variant % 5
    else:
        tile = (4,6,13,15,20,25,61,35,43,45,51,60)[int(key)]
    category = p["interests"][0]
    return {"title":p["title"], "tile":tile, "description":category+" · "+p["paths"][0].split("/")[-1]}


@router.post("")
def invite(body: Invitation, x_session: str = Header()):
    with lock, transaction() as db:
        e = current(x_session, body)
        link = guest.guest_id(x_session)
        key = manager(x_session)
        if not e.finished or not 1 <= len(e.finished["items"]) <= 3:
            raise HTTPException(409,"Finish a nonempty shortlist first")
        db.execute("DELETE FROM invitations WHERE expires<=?", (now(),))
        if db.execute("SELECT count(*) FROM invitations WHERE manager=?", (key,)).fetchone()[0] >= 20:
            raise HTTPException(429,"Invitation limit reached")
        products = {p["id"]:p for p in e.cat.rows}
        choices = [public_card(products[p["id"]]) for p in e.finished["items"]]
        secret = secrets.token_urlsafe(32)
        iid = uid()
        expires = (datetime.now(timezone.utc)+timedelta(days=body.days)).isoformat()
        if link.owner:
            expires = min(expires,db.execute("SELECT expires FROM shoppers WHERE id=?", (link.owner,)).fetchone()[0])
        db.execute("INSERT INTO invitations VALUES(?,?,?,?,?,?,?,0,?,?)",
                   (iid,digest(secret),key,link.owner,link.recipient,now(),expires,body.message or "",json.dumps(choices)))
        return {"id":iid, "invitation":secret, "expires":expires}


@router.get("")
def list_owned(x_session: str = Header('')):
    with lock, transaction() as db:
        return owned(db,manager(x_session))


@router.delete("/{iid}")
def revoke(iid: str, x_session: str = Header('')):
    with lock, transaction() as db:
        if not db.execute("UPDATE invitations SET revoked=1 WHERE id=? AND manager=?",
                          (iid,manager(x_session))).rowcount:
            raise HTTPException(404,"Invitation unavailable")
        return {"revoked":True}


def resolve(db, token):
    if not CAPABILITY.fullmatch(token):
        raise HTTPException(404,"Unavailable")
    row = db.execute("SELECT id,choices,message,expires,revoked FROM invitations WHERE digest=?",
                     (digest(token),)).fetchone()
    if not row:
        raise HTTPException(404,"Unavailable")
    if row["revoked"]:
        raise HTTPException(410,"Revoked")
    if row["expires"]<=now():
        raise HTTPException(410,"Expired")
    return row


@router.post("/open")
def open_link(x_invite: str = Header("")):
    with transaction() as db:
        row = resolve(db,x_invite)
        return {"choices":json.loads(row["choices"]), "message":row["message"]}


@router.post("/vote")
def cast(body: Vote, x_invite: str = Header(""), x_reviewer: str = Header("")):
    with transaction() as db:
        row = resolve(db,x_invite)
        if body.choice>=len(json.loads(row["choices"])) or not re.fullmatch("[a-f0-9]{32}",x_reviewer):
            raise HTTPException(422,"Invalid vote")
        args = (row["id"],digest(x_reviewer))
        old = db.execute("SELECT choice,comment FROM votes WHERE invitation=? AND reviewer=?",args).fetchone()
        if old:
            if tuple(old)==(body.choice,body.comment or ""):
                return {"recorded":True}
            raise HTTPException(409,"Already voted")
        if db.execute("SELECT count(*) FROM votes WHERE invitation=?",args[:1]).fetchone()[0]>=50:
            raise HTTPException(429,"Voting closed")
        db.execute("INSERT INTO votes VALUES(?,?,?,?,?)", (*args,body.choice,body.comment or "",now()))
        return {"recorded":True}
