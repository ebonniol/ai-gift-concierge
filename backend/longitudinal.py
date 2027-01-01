"""Pure preference aggregation and calendar primitives for development and simulation."""
from calendar import isleap
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from typing import Literal, Protocol

import numpy as np
from pydantic import Field

from backend.conversation import Model
from backend.recommend import Profile, root
from backend.shortlist import Discovery


class MemoryPolicy(Model):
    mode: Literal["none","confirmed","equal","weighted","decay"] = "decay"
    weight: float = Field(.18,ge=0,le=.45)
    half_life: int = Field(180,ge=1,le=3650)


class PurchaseRecorder(Protocol):
    def record_completed_demo(self, recipient: str, product_id: str, request_id: str) -> str: ...


RELIABILITY={"conversation":.55,"swipe":.45,"selection":.75}


def aggregate(rows, policy: MemoryPolicy, as_of: datetime, occasion=None):
    if policy.mode=="none":
        return {}
    votes={}
    facts={}
    for r in rows:
        last=datetime.fromisoformat(r["last_seen"])
        if last>as_of or r["status"] not in ("confirmed","pending"):
            continue
        key=root(r["topic"])
        value=r["polarity"]*r["strength"]
        if r["status"]=="confirmed":
            facts.setdefault(key,[]).append(value)
            continue
        if policy.mode=="confirmed":
            continue
        if r.get("occasion") and r["occasion"]!=occasion:
            continue
        w=1.
        if policy.mode!="equal":
            w=RELIABILITY.get(r["source"],.4)*r["confidence"]
        if policy.mode=="decay":
            half=policy.half_life*(.25 if r.get("occasion") else 1)
            w*=2**(-((as_of-last).total_seconds()/86400)/half)
        total,mass=votes.get(key,(0.,0.))
        votes[key]=(total+w*value,mass+w)
    result={k:v/max(1.,mass) for k,(v,mass) in votes.items()}
    for k,values in facts.items():
        result[k]=sum(values)/len(values)
    return result


def personalize(cat,session,cfg,rows,gifts,policy,as_of):
    # Hard identity exclusions apply independently of preference weighting.
    profile=Profile(gifts=[g["product_id"] or g["description"] for g in gifts if g["status"]=="given"])
    e=Discovery(cat,session,cfg,profile)
    r=session.request
    memory=aggregate(rows,policy,as_of,r.occasion.kind)
    overrides={root(q.topic) for q in r.recipient.preferences if q.origin=="explicit"}
    overrides.update(map(root,r.constraints.requested+r.constraints.excluded))
    for k in overrides:
        memory.pop(k,None)
    shift=np.array([sum(memory.get(t,0) for t in p["interests"])/max(1,len(p["interests"])) for p in cat.rows])*policy.weight
    if cfg.ranking in ("content","hybrid"):
        e.initial=np.clip(e.initial+shift,0,1)
        e.anchor=np.clip(e.anchor+shift,0,1)
        e.refresh()
        e.history.clear()
        e.previous=[]
        e.measure()
    e.memory_vector=memory
    return e


def occurrence(event, today: date):
    def on(year):
        month,day=event["month"],event["day"]
        if month==2 and day==29 and not isleap(year):
            day=28
        return date(year,month,day)
    if not event["annual"]:
        d=on(event["year"])
        return d if d>=today else None
    year=max(today.year,event["year"] or today.year)
    d=on(year)
    return on(year+1) if d<today else d


def reminder(event, instant, zone):
    local=instant.astimezone(ZoneInfo(zone)).date()
    d=occurrence(event,local)
    if not d:
        return None
    start=d-timedelta(days=event["lead"])
    return dict(on=d.isoformat(),remind_on=start.isoformat(),due=bool(event["reminder"] and local>=start))


def calendar_event(event,name,day,instant):
    def escape(s):
        return s.replace(chr(92),chr(92)*2).replace("\r","").replace("\n",r"\n").replace(",",r"\,").replace(";",r"\;")
    def fold(line):
        out=""
        length=0
        for ch in line:
            size=len(ch.encode("utf8"))
            if length+size>75:
                out+="\r\n "
                length=1
            out+=ch
            length+=size
        return out
    lines=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Gift Concierge//Occasions//EN",
           "BEGIN:VEVENT",f"UID:{event['id']}@gift.local",
           "DTSTAMP:"+instant.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
           "DTSTART;VALUE=DATE:"+day.strftime("%Y%m%d"),
           "DTEND;VALUE=DATE:"+(day+timedelta(days=1)).strftime("%Y%m%d"),
           "SUMMARY:"+escape(name+" - "+event["kind"])]
    if event["annual"]:
        lines.append("RRULE:FREQ=YEARLY"+(";BYMONTH=2;BYMONTHDAY=-1" if (event["month"],event["day"])==(2,29) else ""))
    if event["reminder"]:
        lines.extend(["BEGIN:VALARM","ACTION:DISPLAY","DESCRIPTION:Gift reminder",
                      f"TRIGGER:-P{event['lead']}D","END:VALARM"])
    lines.extend(["END:VEVENT","END:VCALENDAR"])
    return "\r\n".join(map(fold,lines))+"\r\n"
