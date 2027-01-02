"""Consent, private profiles, evidence review, gifts and occasion endpoints."""
from datetime import date, datetime, timedelta, timezone
from typing import Literal, Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import secrets

from fastapi import APIRouter, Header, HTTPException, Response
from pydantic import Field, model_validator

from backend import guest
from backend.api import forget, lock, read, runs, store
from backend.conversation import Model, ShoppingSession
from backend.longitudinal import MemoryPolicy, calendar_event, reminder, personalize
from backend.recommend import demo_catalog
from backend.recommend_api import Revision, current
from backend.shortlist import Config
from backend.storage import now, uid

router=APIRouter(prefix="/api/memory")
Short=Annotated[str,Field(max_length=80,min_length=1)]


class Options(MemoryPolicy):
    mode: Literal["none","confirmed","equal","weighted","decay"]="weighted"
    memory: bool=True
    reminders: bool=False
    zone: Short="America/Los_Angeles"

    @model_validator(mode="after")
    def timezone_valid(self):
        try:
            ZoneInfo(self.zone)
        except (ValueError,ZoneInfoNotFoundError):
            raise ValueError("Invalid timezone")
        return self


class Consent(Options):
    consent: Literal[True]


class Person(Model):
    name: Short
    nickname: Short | None=None
    relationship: Short
    age: int | None=Field(None,ge=0,le=125)


class Fact(Model):
    topic: Short
    polarity: Literal[-1,1]=1
    strength: float=Field(1,gt=0,le=1)


class Review(Fact):
    decision: Literal["confirm","reject"]


class Gift(Model):
    product_id: Short | None=None
    description: str=Field(max_length=250)
    occasion: Short | None=None
    day: date
    status: Literal["saved","selected","planned","given","cancelled"]
    notes: str | None=None
    reaction: str | None=None


class AddGift(Gift):
    request_id: Short


class Event(Model):
    kind: Short
    month: int=Field(ge=1,le=12)
    day: int=Field(ge=1,le=31)
    year: int | None=Field(None,ge=1,le=9998)
    annual: bool=True
    lead: int=Field(14,ge=0,le=365)
    reminder: bool=True

    @model_validator(mode="after")
    def valid_date(self):
        if not self.annual and not self.year:
            raise ValueError("Year required for one-time event")
        date(self.year or 2000,self.month,self.day)
        return self


class Start(Model):
    recipient: str | None=None
    event: str | None=None


def invalidate(rid=None,remove=False):
    for key,b in list(guest.bindings.items()):
        if b.owner==guest.owner() and (not rid or b.recipient==rid or remove):
            runs.pop(key,None)
            if remove:
                forget(key)


def settings(db):
    return db.get("shoppers",guest.owner())


def enabled(db):
    data=settings(db)
    if not data["memory"]:
        raise HTTPException(409,"Memory paused")
    return data


def view(db,rid):
    return dict(db.get("recipients",rid),**{k:db.list(k,rid) for k in ("preferences","gifts","occasions")})


def check(db,table,key,rid):
    if db.get(table,key)["recipient"]!=rid:
        raise HTTPException(404,"Record unavailable")


def touch(db,rid):
    db.update("recipients",rid,{"modified":now()})
    invalidate(rid)


@router.post("/consent")
def consent(body: Consent,response: Response):
    with lock:
        if guest.active.get() or not body.memory:
            raise HTTPException(409,"Use settings for an existing guest")
        token=secrets.token_urlsafe(32)
        expiry=(datetime.now(timezone.utc)+timedelta(days=30)).isoformat()
        guest.repository.get().register(token,dict(body.model_dump(),expires=expiry))
        response.set_cookie(guest.COOKIE,token,max_age=guest.TTL,httponly=True,secure=guest.SECURE,
                            samesite="lax",path="/api")
        return {"enabled":True}


@router.get("")
def overview():
    if not guest.active.get():
        return {"settings":None,"recipients":[]}
    with guest.transaction() as db:
        s=settings(db)
        return {"settings":{k:s[k] for k in Options.model_fields},"recipients":db.list("recipients")}


@router.put("/settings")
def configure(body: Options):
    with lock,guest.transaction() as db:
        db.update("shoppers",guest.owner(),body.model_dump())
        invalidate(remove=not body.memory)
        return {"updated":True}


@router.get("/export")
def export_data(response: Response):
    with lock,guest.transaction() as db:
        data=settings(db)
        data.pop("digest")
        response.headers["Content-Disposition"]='attachment; filename="gift-memory.json"'
        from backend.consult import owned
        return dict(shopper=data,consultations=owned(db.db,guest.owner()),recipients=[view(db,p["id"]) for p in db.list("recipients")])


@router.delete("")
def erase(response: Response):
    with lock,guest.transaction() as db:
        db.delete("shoppers",guest.owner())
        invalidate(remove=True)
        response.delete_cookie(guest.COOKIE,path="/api",secure=guest.SECURE,httponly=True)
        return {"deleted":True}


@router.get("/recipients")
def people():
    return overview()["recipients"]


@router.post("/recipients")
def create(body: Person):
    with lock,guest.transaction() as db:
        enabled(db)
        return db.insert("recipients",dict(body.model_dump(),created=now(),modified=now()))


@router.get("/recipients/{rid}")
def detail(rid: str):
    with guest.transaction() as db:
        return view(db,rid)


@router.put("/recipients/{rid}")
def edit(rid: str,body: Person):
    with lock,guest.transaction() as db:
        enabled(db)
        row=db.update("recipients",rid,dict(body.model_dump(),modified=now()))
        invalidate(rid,True)
        return row


@router.delete("/recipients/{rid}")
def remove(rid: str):
    with lock,guest.transaction() as db:
        db.delete("recipients",rid)
        invalidate(rid,True)
        return {"deleted":True}


@router.post("/start")
def start(body: Start,x_session: str=Header()):
    with lock,guest.transaction() as db:
        s=enabled(db)
        read(x_session)
        instant=datetime.now(timezone.utc)
        state=ShoppingSession(today=instant.astimezone(ZoneInfo(s["zone"])).date())
        if body.recipient:
            p=db.get("recipients",body.recipient)
            state.recipient_id=p["id"]
            state.request.recipient.name=p["name"]
            state.request.recipient.relationship=p["relationship"]
            state.request.evidence.update({"recipient.name":"stored","recipient.relationship":"stored"})
        if body.event:
            check(db,"occasions",body.event,body.recipient)
            event=db.get("occasions",body.event)
            schedule=reminder(event,instant,s["zone"])
            if not schedule:
                raise HTTPException(409,"Past occasion")
            state.request.occasion.kind=event["kind"]
            state.request.occasion.on=date.fromisoformat(schedule["on"])
        guest.bindings[x_session]=guest.Binding(guest.owner(),body.recipient,temporary=not body.recipient)
        runs.pop(x_session,None)
        store.put(x_session,state)
        return state


def confirm(db,rid,body,source=None):
    topic=body.topic.casefold()
    for row in db.list("preferences",rid):
        if row["topic"]==topic and row["status"] in ("confirmed","pending"):
            db.update("preferences",row["id"],{"status":"superseded"})
    values=dict(body.model_dump(exclude={"decision"}),topic=topic,status="confirmed",confidence=1.,last_seen=now())
    if source:
        return db.update("preferences",source,values)
    return db.insert("preferences",dict(values,recipient=rid,session_id=uid(),first_seen=now(),source="shopper"))


@router.post("/recipients/{rid}/preferences")
def add_fact(rid: str,body: Fact):
    with lock,guest.transaction() as db:
        enabled(db)
        row=confirm(db,rid,body)
        touch(db,rid)
        return row


@router.put("/recipients/{rid}/preferences/{key}")
def review(rid: str,key: str,body: Review):
    with lock,guest.transaction() as db:
        enabled(db)
        check(db,"preferences",key,rid)
        row=db.get("preferences",key)
        if row["status"] not in ("pending","confirmed"):
            raise HTTPException(409,"Evidence already resolved")
        if body.decision=="confirm":
            if any(p["id"]!=key and p["topic"]==body.topic.casefold() and
                   p["session_id"]==row["session_id"] and p["source"]==row["source"]
                   for p in db.list("preferences",rid)):
                raise HTTPException(409,"Review the existing topic instead")
            row=confirm(db,rid,body,key)
        else:
            row=db.update("preferences",key,{"status":"rejected","last_seen":now()})
        touch(db,rid)
        return row


@router.post("/capture")
def capture(x_session: str=Header(),save_selection: Revision | None=None):
    with lock,guest.transaction() as db:
        enabled(db)
        state=read(x_session)
        link=guest.guest_id(x_session)
        rid=link.recipient
        db.get("recipients",rid)
        if save_selection:
            e=current(x_session,save_selection)
            if not e.selected:
                raise HTTPException(409,"Select an idea first")
            day=datetime.now(ZoneInfo(settings(db)["zone"])).date()
            gift=AddGift(request_id=save_selection.run_id+"-"+e.selected,product_id=e.selected,
                         description="Selected idea",day=day,status="selected",occasion=state.request.occasion.kind)
            previous=next((g for g in db.list("gifts",rid) if g["request_id"]==gift.request_id),None)
            if previous and previous["status"]=="saved":
                db.update("gifts",previous["id"],dict(status="selected",modified=now()))
            if not previous:
                db.insert("gifts",dict(snapshot_gift(gift),recipient=rid,created=now(),modified=now()))
        seen={(r["session_id"],r["topic"]) for r in db.list("preferences",rid)}
        signals={}
        run=runs.get(x_session)
        if run:
            e=run[1]
            for p,v in zip(e.cat.rows,e.votes):
                if v>0:
                    topic=p["interests"][0].casefold()
                    selected=e.selected==p["id"]
                    signals[topic]=(1,"selection" if selected else "swipe",.7 if selected else .35*int(v))
            if e.selected:
                p=next(p for p in e.cat.rows if p["id"]==e.selected)
                signals[p["interests"][0].casefold()]=(1,"selection",.7)
        for q in state.request.recipient.preferences:
            signals[q.topic.casefold()]=(1 if q.polarity=="positive" else -1,"conversation",q.confidence)
        added=[]
        for topic,(sign,source,confidence) in signals.items():
            if (link.session_id,topic) in seen:
                continue
            added.append(db.insert("preferences",dict(recipient=rid,topic=topic,polarity=sign,confidence=confidence,
                strength=.8,source=source,status="pending",session_id=link.session_id,
                first_seen=now(),last_seen=now(),occasion=state.request.occasion.kind if source!="conversation" else None)))
        if added or save_selection:
            touch(db,rid)
        return added


def snapshot_gift(body):
    values=body.model_dump(mode="json")
    if body.product_id:
        p=next((p for p in demo_catalog().rows if p["id"]==body.product_id),None)
        if not p:
            raise HTTPException(422,"Unknown demo listing")
        values["description"]=p["title"]
    return values


@router.post("/recipients/{rid}/gifts")
def add_gift(rid: str,body: AddGift):
    with lock,guest.transaction() as db:
        enabled(db)
        for row in db.list("gifts",rid):
            if row["request_id"]==body.request_id:
                return row
        row=db.insert("gifts",dict(snapshot_gift(body),recipient=rid,created=now(),modified=now()))
        touch(db,rid)
        return row


@router.put("/recipients/{rid}/gifts/{key}")
def update_gift(rid: str,key: str,body: Gift):
    with lock,guest.transaction() as db:
        enabled(db)
        check(db,"gifts",key,rid)
        row=db.update("gifts",key,dict(snapshot_gift(body),modified=now()))
        touch(db,rid)
        return row


@router.post("/recipients/{rid}/occasions")
def add_event(rid: str,body: Event):
    with lock,guest.transaction() as db:
        enabled(db)
        touch(db,rid)
        return db.insert("occasions",dict(body.model_dump(),recipient=rid,created=now(),modified=now()))


@router.put("/recipients/{rid}/occasions/{key}")
def update_event(rid: str,key: str,body: Event):
    with lock,guest.transaction() as db:
        enabled(db)
        check(db,"occasions",key,rid)
        row=db.update("occasions",key,dict(body.model_dump(),modified=now()))
        invalidate(rid,True)
        touch(db,rid)
        return row


@router.delete("/recipients/{rid}/{collection}/{key}")
def remove_child(rid: str,collection: Literal["preferences","gifts","occasions"],key: str):
    with lock,guest.transaction() as db:
        check(db,collection,key,rid)
        db.delete(collection,key)
        if collection=="occasions":
            invalidate(rid,True)
        touch(db,rid)
        return {"deleted":True}


@router.get("/upcoming")
def upcoming():
    with lock,guest.transaction() as db:
        s=settings(db)
        result=[]
        instant=datetime.now(timezone.utc)
        if not s["memory"] or not s["reminders"]:
            return []
        for event in db.list("occasions"):
            schedule=reminder(event,instant,s["zone"])
            if not schedule or not event["reminder"]:
                continue
            p=view(db,event["recipient"])
            state=ShoppingSession(today=instant.astimezone(ZoneInfo(s["zone"])).date())
            state.request.occasion.kind=event["kind"]
            e=personalize(demo_catalog(),state,Config(),p["preferences"],p["gifts"],guest.policy(s),instant)
            scores=e.scores()
            ids=sorted((i for i in range(len(scores)) if e.valid[i]),key=lambda i:-scores[i])
            result.append(dict(schedule,event=event["id"],recipient=p["id"],name=p["name"],kind=event["kind"],
                               previous=[g["description"] for g in p["gifts"] if g["status"]=="given"],
                               saved_ideas=[g["description"] for g in p["gifts"] if g["status"] in ("saved","selected","planned")],
                               ideas=[e.cat.rows[i]["title"] for i in ids[:3]]))
        return sorted(result,key=lambda r:r["on"])


@router.get("/calendar/{key}")
def calendar(key: str):
    with guest.transaction() as db:
        s=settings(db)
        event=db.get("occasions",key)
        event["reminder"]=bool(s["reminders"] and event["reminder"])
        p=db.get("recipients",event["recipient"])
        instant=datetime.now(timezone.utc)
        schedule=reminder(event,instant,s["zone"])
        if not schedule:
            raise HTTPException(409,"Past occasion")
        return Response(calendar_event(event,p["name"],date.fromisoformat(schedule["on"]),instant),
                        media_type="text/calendar",headers={"Content-Disposition":'attachment; filename="occasion.ics"'})
