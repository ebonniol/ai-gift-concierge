from datetime import date,datetime,timezone,timedelta
import sqlite3
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.storage import SQLite, MIGRATIONS
from backend.longitudinal import occurrence,reminder,aggregate,MemoryPolicy
from scripts.phase5_sim import simulate

M="/api/memory"
R=M+"/recipients"
LAB="/api/recommendations/"
PERSON={"name":"Steven","relationship":"brother","nickname":"Stevie"}
BD={"kind":"birthday","month":2,"day":29,"annual":True,"lead":7}


@pytest.fixture
def db(tmp_path,monkeypatch):
    path=tmp_path/"people.sqlite3"
    repo=SQLite(path)
    monkeypatch.setattr(app.state,"repo",repo)
    return path


def opt_in(c):
    res=c.post(M+"/consent",json={"consent":True,"reminders":True})
    assert res.status_code==200
    assert "HttpOnly" in res.headers["set-cookie"] and "samesite=lax" in res.headers["set-cookie"].lower()
    c.headers["X-Session"]=c.post("/api/sessions").json()["token"]
    pid=c.post(R,json=PERSON).json()["id"]
    return pid


def test_migrations(db):
    for _ in range(2):
        repo=SQLite(db)
        with repo.connect() as conn:
            assert conn.execute("PRAGMA user_version").fetchone()[0]==len(MIGRATIONS)
            assert conn.execute("PRAGMA foreign_keys").fetchone()[0]==1
            with pytest.raises(sqlite3.IntegrityError):
                conn.execute("INSERT INTO recipients(id,owner,name,relationship,created,modified) VALUES ('1','missing','a','b','c','d')")


def test_guest_persistence_and_deletion(db):
    with TestClient(app) as c:
        assert c.post(R,json=PERSON).status_code==401
        assert c.post(M+"/consent",json={"consent":False}).status_code==422
        assert c.post(M+"/consent",headers={"Origin":"https://outside.invalid"},json={"consent":True}).status_code==403
        pid=opt_in(c)
        app.state.repo=SQLite(db)
        assert c.get(R).json()[0]["name"]=="Steven"
        assert c.put(R+"/"+pid,json=dict(PERSON,name="Steve")).json()["name"]=="Steve"
        c.post(R+"/"+pid+"/occasions",json=BD)
        response=c.get(M+"/export")
        assert "digest" not in response.text and response.json()["recipients"][0]["occasions"]
        assert "no-store" in response.headers["cache-control"]
        assert c.delete(M).is_success
        assert not c.get(R).json()
        with sqlite3.connect(db) as conn:
            for table in ("shoppers","recipients","gifts","occasions","preferences"):
                assert not conn.execute(f"SELECT * FROM {table}").fetchall()


def test_cross_guest_and_expiry(db):
    with TestClient(app) as a, TestClient(app) as b:
        pid=opt_in(a)
        other=opt_in(b)
        event=a.post(R+"/"+pid+"/occasions",json=BD).json()
        for url in (R+"/"+pid,M+"/calendar/"+event["id"]):
            assert b.get(url).status_code==404
        assert b.post(R+"/"+pid+"/preferences",json={"topic":"tea"}).status_code==404
        assert b.post(M+"/start",json={"recipient":pid}).status_code==404
        assert b.delete(R+"/"+other+"/occasions/"+event["id"]).status_code==404
        assert b.get("/api/session",headers={"X-Session":a.headers["X-Session"]}).status_code==404
        with sqlite3.connect(db) as conn:
            conn.execute("UPDATE shoppers SET expires='2000-01-01'")
        assert not a.get(R).json() and a.get("/api/session").status_code==404


def test_recipient_matching(db):
    with TestClient(app) as c:
        pid=opt_in(c)
        def say(text):
            return c.post("/api/messages",json={"text":text}).json()
        assert say("I need another birthday gift for Steven")["recipient_id"]==pid
        assert say("I'm shopping for Stevie again")["recipient_id"]==pid
        mom=c.post(R,json={"name":"Alice","relationship":"mother"}).json()
        assert say("I'm shopping for Mom again")["recipient_id"]==mom["id"]
        c.post(R,json={"name":"Bea","relationship":"mother"})
        s=say("For my mother")
        assert not s["recipient_id"] and len(s["matches"])==2
        assert say("A gift for Stephen")["recipient_id"] is None
        assert c.post(M+"/start",json={}).json()["recipient_id"] is None
        assert say("Shopping for Steven again")["recipient_id"] is None


def test_evidence_and_initialization(db):
    with TestClient(app) as c:
        pid=opt_in(c)
        base=R+"/"+pid
        c.post(M+"/start",json={"recipient":pid})
        c.post("/api/messages",json={"text":"He loves gardening and chess, under $30. No tech"})
        rows=c.post(M+"/capture").json()
        assert sorted(x["topic"] for x in rows)==["chess","gardening"]
        assert c.post(M+"/capture").json()==[]
        for r in rows:
            decision="confirm" if r["topic"]=="gardening" else "reject"
            assert c.put(base+"/preferences/"+r["id"],json={"topic":r["topic"],"decision":decision}).is_success
        c.post(M+"/start",json={"recipient":pid})
        e=c.post(LAB+"init",json={}).json()
        assert e["memory"]=={"Gardening":1.}
        assert e["remaining"]==240
        c.post(base+"/preferences",json={"topic":"gardening","polarity":-1})
        assert c.get(LAB+"state").status_code==409
        assert c.post(LAB+"init",json={}).json()["memory"]["Gardening"]==-1
        c.post("/api/messages",json={"text":"He loves gardening"})
        assert "Gardening" not in c.post(LAB+"init",json={}).json()["memory"]


def test_gifts_and_occasions(db):
    with TestClient(app) as c:
        pid=opt_in(c)
        base=R+"/"+pid
        path=base+"/gifts"
        gift=dict(product_id="synthetic:0",description="projector",status="selected",day="2026-02-01")
        item=c.post(path,json=dict(gift,request_id="one")).json()
        assert item["id"]==c.post(path,json=dict(gift,request_id="one")).json()["id"]
        c.post(M+"/start",json={"recipient":pid})
        assert c.post(LAB+"init",json={}).json()["remaining"]==240
        assert c.put(path+"/"+item["id"],json=dict(gift,status="given",reaction="loved it")).is_success
        assert c.post(LAB+"init",json={}).json()["remaining"]==239
        event=c.post(base+"/occasions",json=BD).json()
        assert c.post(base+"/occasions",json=dict(BD,month=2,day=30)).status_code==422
        assert c.post(base+"/occasions",json=dict(BD,annual=False)).status_code==422
        assert len(c.get(M+"/upcoming").json())==1
        assert "Portable mini projector" in c.get(M+"/upcoming").json()[0]["previous"]
        ics=c.get(M+"/calendar/"+event["id"])
        assert b"BEGIN:VCALENDAR\r\n" in ics.content and "BYMONTHDAY=-1" in ics.text and "TRIGGER:-P7D" in ics.text
        assert c.delete(path+"/"+item["id"]).is_success
        assert c.delete(base).is_success
        assert c.get(M+"/upcoming").json()==[]
        assert c.get(LAB+"state").status_code==404


def test_dates_and_decay():
    assert occurrence(dict(BD,year=None),date(2027,1,1))==date(2027,2,28)
    assert occurrence(dict(BD,year=None),date(2027,3,1))==date(2028,2,29)
    assert occurrence(dict(BD,annual=False,year=2024),date(2026,1,1)) is None
    t=datetime(2027,2,21,3,tzinfo=timezone.utc)
    event=dict(BD,year=None,reminder=True)
    assert reminder(event,t,"UTC")["due"]
    assert not reminder(event,t,"America/Los_Angeles")["due"]
    row=dict(status="pending",topic="coffee",polarity=1,source="swipe",strength=1,confidence=1,last_seen=t.isoformat())
    policy=MemoryPolicy(half_life=30)
    assert aggregate([row],policy,t+timedelta(days=30))["Kitchen"]==pytest.approx(.225)
    assert not aggregate([row],policy,t-timedelta(days=1))
    assert aggregate([row,dict(row,status="confirmed",polarity=-1)],policy,t)=={"Kitchen":-1}


def test_longitudinal():
    assert simulate(21002,visits=2)==simulate(21002)[:2]
    assert simulate(21000,mode="none",visits=1)==simulate(21000,visits=1)


@pytest.mark.parametrize("lead",[7,14,30])
@pytest.mark.parametrize("zone,offset",[("UTC",0),("America/Los_Angeles",-8),("Asia/Tokyo",9)])
@pytest.mark.parametrize("days",[1,0,-1])
def test_local_reminder_window(lead,zone,offset,days):
    event=dict(BD,year=None,lead=lead,reminder=True)
    moment=datetime(2027,2,28,tzinfo=timezone.utc)-timedelta(days=lead+days,hours=offset)
    result=reminder(event,moment,zone)
    assert result["due"]==(days<=0)
    assert result["remind_on"]==(date(2027,2,28)-timedelta(days=lead)).isoformat()


def test_pause_and_revise(db):
    with TestClient(app) as c:
        pid=opt_in(c)
        base=R+"/"+pid
        c.post(M+"/start",json={"recipient":pid})
        path=base+"/occasions"
        event=c.post(path,json=BD).json()
        assert c.put(path+"/"+event["id"],json=dict(BD,lead=30)).json()["lead"]==30
        assert c.put(M+"/settings",json={"memory":False}).is_success
        assert c.get("/api/session").status_code==404
        assert c.get(M+"/upcoming").json()==[]
        assert c.post(base+"/preferences",json={"topic":"music"}).status_code==409
        assert c.put(M+"/settings",json={"memory":True,"reminders":True}).is_success
        assert c.delete(path+"/"+event["id"]).is_success
        assert not c.get(M+"/upcoming").json()


def test_save_selection(db):
    with TestClient(app) as c:
        pid=opt_in(c)
        c.post(M+"/start",json={"recipient":pid})
        def act(path,run,**extra):
            return c.post(LAB+path,json=dict(run_id=run["run_id"],revision=run["revision"],**extra)).json()
        run=c.post(LAB+"init",json={}).json()
        run=act("finish",run)
        product=run["shortlist"]["items"][0]["id"]
        run=act("select",run,product_id=product)
        assert not c.get(R+"/"+pid).json()["gifts"]
        version=dict(run_id=run["run_id"],revision=run["revision"])
        assert c.post(M+"/capture",json=version).is_success
        assert c.post(M+"/capture",json=version).status_code==409
        detail=c.get(R+"/"+pid).json()
        assert [r["status"] for r in detail["gifts"]]==["selected"]
        assert detail["preferences"][0]["source"]=="selection"
        assert detail["preferences"][0]["status"]=="pending"
