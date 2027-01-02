"""Guest boundary. A conversation capability alone cannot read a guest profile."""
from contextvars import ContextVar
from dataclasses import dataclass,field
from datetime import datetime,timezone
import os
import re
from time import monotonic

from fastapi import HTTPException
from fastapi.responses import JSONResponse

from backend.storage import uid
from backend.conversation import RELATIONS
from backend.longitudinal import MemoryPolicy,personalize

COOKIE="gift_guest"
SECURE=os.environ.get("GIFT_HTTPS")=="1"
TTL=30*86400
active=ContextVar("guest",default=None)
repository=ContextVar("repo",default=None)


@dataclass
class Binding:
    owner: str | None
    recipient: str | None=None
    session_id: str=field(default_factory=uid)
    receipts: dict=field(default_factory=dict)
    temporary: bool=False
    touched: float=field(default_factory=monotonic)


bindings:dict[str,Binding]={}


def owner():
    if not active.get():
        raise HTTPException(401,"Enable memory first")
    return active.get()


def transaction():
    return repository.get().transaction(owner())


def guest_id(token):
    link=bindings.get(token)
    if not link or link.owner!=active.get() or monotonic()-link.touched>7200:
        raise HTTPException(404,"Session unavailable")
    link.touched=monotonic()
    return link


async def boundary(request,call_next):
    if not request.url.path.startswith("/api/"):
        return await call_next(request)
    origin=request.headers.get("origin")
    allowed=os.environ.get("GIFT_ORIGIN","http://127.0.0.1:15173")
    if request.method not in ("GET","HEAD") and (
        request.headers.get("sec-fetch-site")=="cross-site" or
        (origin and origin not in {allowed,str(request.base_url).rstrip("/")})
    ):
        return JSONResponse({"detail":"Foreign origin"},403)
    repo=request.app.state.repo
    identity=repo.identify(request.cookies.get(COOKIE))
    a=active.set(identity)
    b=repository.set(repo)
    try:
        response=await call_next(request)
        response.headers["Cache-Control"]="no-store"
        response.headers["Referrer-Policy"]="no-referrer"
        return response
    finally:
        active.reset(a)
        repository.reset(b)


def identify(text,state,link):
    """Only match on recipient cues. Never blend existing shopping contexts."""
    if not link.owner or link.temporary:
        return
    if re.search(r"\b(reset|start over|new (shopping )?session|new recipient|someone else)\b",text,re.I):
        link.recipient=None
        return
    with transaction() as db:
        people=db.list("recipients")
    def named(p):
        return any(re.search(r"(?<!\w)"+re.escape(n)+r"(?!\w)",text,re.I)
                   for n in [p["name"],p["nickname"]] if n)
    def relation(p):
        rel=p["relationship"].lower()
        return next((k for k,v in RELATIONS.items() if rel in v.split()),rel)

    has_name=bool(re.search(r"\b(for|named|called|switch to|recipient|my)\s+",text,re.I))
    direct=[p for p in people if named(p)] if has_name else []
    mentioned=[p for p in people if (has_name or len(text.split())<=3) and any(re.search(r"\b"+re.escape(k)+r"\b",text,re.I)
               for k in RELATIONS.get(relation(p),relation(p)).split())]
    if not direct and not mentioned:
        from difflib import SequenceMatcher
        cue=re.search(r"\b(?:for|named|called|switch to)\s+([\w-]+)",text,re.I)
        if cue:
            possible=[p for p in people if any(SequenceMatcher(None,cue[1].lower(),n.lower()).ratio()>=.8
                      for n in (p["name"],p["nickname"]) if n)]
            if possible:
                link.recipient=None
                state.matches=[{k:p[k] for k in ("id","name","relationship")} for p in possible]
                state.history[-1].text="Possible name match. Choose a profile or continue without saving."
                return
        if any(x.kind in ("reset","recipient") for x in state.result.intents):
            link.recipient=None
        return
    matches=direct+[p for p in mentioned if p not in direct]
    if len(matches)==1:
        link.recipient=matches[0]["id"]
        state.recipient_id=link.recipient
    else:
        link.recipient=None
        state.matches=[{"id":p["id"],"name":p["name"],"relationship":p["relationship"]} for p in matches]
        state.history[-1].text="Which saved recipient do you mean? Choose a profile or continue without saving."


def policy(shopper):
    return MemoryPolicy(**{k:shopper[k] for k in ("weight","mode","half_life")})


def build(cat,s,config,token):
    from backend.shortlist import Discovery
    link=guest_id(token)
    if not link.recipient:
        return Discovery(cat,s,config)
    with transaction() as db:
        person=db.get("recipients",link.recipient)
        settings=db.get("shoppers",link.owner)
        if not settings["memory"]:
            return Discovery(cat,s,config)
        preferences=[x for x in db.list("preferences",person["id"])
                     if x["session_id"]!=link.session_id or x["status"]=="confirmed"]
        return personalize(cat,s,config,preferences,db.list("gifts",person["id"]),
                           policy(settings),datetime.now(timezone.utc))
