from concurrent.futures import ThreadPoolExecutor
import sqlite3

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.storage import SQLite, MIGRATIONS
from backend import api

C="/api/consult"
M="/api/memory"
LAB="/api/recommendations/"
PAY="/api/checkout/"


@pytest.fixture
def db(tmp_path,monkeypatch):
    path=tmp_path/"journey.sqlite3"
    monkeypatch.setattr(app.state,"repo",SQLite(path))
    return path


def start(c,save=True):
    if save:
        c.post(M+"/consent",json={"consent":True}).raise_for_status()
    c.headers["X-Session"]=c.post("/api/sessions").json()["token"]
    path=None
    if save:
        pid=c.post(M+"/recipients",json={"name":"Fictional Ava","relationship":"mother"}).json()["id"]
        path=M+"/recipients/"+pid
        c.post(M+"/start",json={"recipient":pid}).raise_for_status()
    c.post("/api/messages",json={"text":"She loves gardening, under $60"}).raise_for_status()
    r=c.post(LAB+"init",json={"learner":"fixed","policy":"ucb"}).json()
    def version(r):
        return dict(run_id=r["run_id"],revision=r["revision"])
    r=c.post(LAB+"finish",json=version(r)).json()
    product=r["shortlist"]["items"][0]["id"]
    r=c.post(LAB+"select",json=dict(version(r),product_id=product)).json()
    return path,version(r),dict(version(r),product_id=product)


def test_invitations(db):
    with TestClient(app) as a,TestClient(app) as b,TestClient(app) as reviewer:
        path,v,p=start(a)
        start(b)
        for text in ["$60","under sixty dollars","555-555-5555","Fictional Ava"]:
            assert a.post(C,json=dict(v,message=text)).status_code==422
        invitation=a.post(C,json=dict(v,message="Which would you choose?")).json()
        token=invitation["invitation"]
        with sqlite3.connect(db) as conn:
            assert token not in str(conn.execute("SELECT * FROM invitations").fetchall())
        assert not b.get(C).json()
        assert b.delete(C+"/"+invitation["id"]).status_code==404
        header={"X-Invite":token,"X-Reviewer":"a"*32}
        assert reviewer.post(C+"/open").status_code==404
        public=reviewer.post(C+"/open",headers=header)
        assert set(public.json())=={"choices","message"}
        assert len(public.json()["choices"])==3
        assert all(set(x)=={"tile","title","description"} for x in public.json()["choices"])
        assert all(k not in public.text for k in ("price","budget","Fictional","score","synthetic:","$","session"))
        assert public.headers["cache-control"]=="no-store" and public.headers["referrer-policy"]=="no-referrer"
        choice={"choice":1,"comment":"Great for spring!"}
        for _ in range(2):
            assert reviewer.post(C+"/vote",headers=header,json=choice).is_success
        assert reviewer.post(C+"/vote",headers=header,json={"choice":2}).status_code==409
        assert reviewer.post(C+"/vote",headers=header,json={"choice":3}).status_code==422
        assert a.get(C).json()[0]["votes"]==[choice]
        exported=a.get(M+"/export")
        assert token not in exported.text and "Great for spring!" in exported.text
        a.delete(C+"/"+invitation["id"]).raise_for_status()
        for op in ("/open","/vote"):
            assert reviewer.post(C+op,headers=header,json=choice).status_code==410
        header["X-Invite"]=a.post(C,json=v).json()["invitation"]
        with sqlite3.connect(db) as conn:
            conn.execute("UPDATE invitations SET expires='2001-01-01'")
        for op in ("/open","/vote"):
            assert reviewer.post(C+op,headers=header,json=choice).status_code==410


@pytest.mark.parametrize("target",["recipient","guest"])
def test_cascade(db,target):
    with TestClient(app) as c:
        path,v,p=start(c)
        token=c.post(C,json=v).json()["invitation"]
        header={"X-Invite":token,"X-Reviewer":"b"*32}
        c.post(C+"/vote",headers=header,json={"choice":0}).raise_for_status()
        c.delete(path if target=="recipient" else M).raise_for_status()
        assert c.post(C+"/open",headers=header).status_code==404
        with sqlite3.connect(db) as conn:
            for table in ["invitations","votes"]:
                assert conn.execute("SELECT count(*) FROM "+table).fetchone()[0]==0


@pytest.mark.parametrize("persistent",[True,False])
def test_order(db,persistent):
    with TestClient(app) as c:
        path,v,p=start(c,persistent)
        info=c.post(PAY+"review",json=p).json()
        assert info["price"]<=6000 and info["options"]==["pickup","delivery"]
        if persistent:
            assert c.post(PAY+"idea",json=p).json()["status"]=="saved"
        order=dict(p,fulfillment="pickup")
        assert c.post(PAY+"confirm",json=dict(order,fulfillment="drone")).status_code==422
        with ThreadPoolExecutor(2) as pool:
            results=list(pool.map(lambda _:c.post(PAY+"confirm",json=order).json(),range(2)))
        assert results[0]==results[1]==c.post(PAY+"confirm",json=order).json()
        assert results[0]["persistent"]==persistent
        assert c.post(PAY+"confirm",json=dict(order,fulfillment="delivery")).status_code==409
        if persistent:
            gifts=c.get(path).json()["gifts"]
            assert [g["status"] for g in gifts]==["planned"]
        else:
            with sqlite3.connect(db) as conn:
                for table in ["shoppers","recipients","gifts"]:
                    assert not conn.execute("SELECT * FROM "+table).fetchall()


def test_new_constraints_block_confirmation(db):
    with TestClient(app) as c:
        path,v,p=start(c)
        session=api.store.get(c.headers["X-Session"])
        session.request.constraints.maximum=1
        assert c.post(PAY+"confirm",json=dict(p,fulfillment="delivery")).status_code==409
        session.request.constraints.maximum=6000
        session.request.recipient.owned=[p["product_id"]]
        assert c.post(PAY+"confirm",json=dict(p,fulfillment="pickup")).status_code==409
        assert not c.get(path).json()["gifts"]


def test_upgrade(tmp_path):
    path=tmp_path/"upgrade.sqlite3"
    with sqlite3.connect(path) as conn:
        conn.executescript("".join(MIGRATIONS[:2])+" PRAGMA user_version=2;")
        conn.execute("INSERT INTO shoppers VALUES('a','d','2026','2099',1,0,'UTC','weighted',0.18,180)")
        conn.execute("INSERT INTO recipients VALUES('b','a','Ava',NULL,'mother',NULL,'2026','2026')")
        conn.execute("INSERT INTO gifts VALUES('g','b','k',NULL,'Book',NULL,'given','2026',NULL,NULL,'2026','2026')")
    with SQLite(path).transaction("a") as repo:
        assert repo.get("gifts","g")["status"]=="given"


def test_anonymous_invitation_management(db):
    with TestClient(app) as a,TestClient(app) as b:
        _,version,_=start(a,False)
        start(b,False)
        assert a.post(C,json=dict(version,days=31)).status_code==422
        issued=a.post(C,json=dict(version,days=1)).json()
        assert not b.get(C).json()
        assert b.delete(C+"/"+issued["id"]).status_code==404
        assert a.delete(C+"/"+issued["id"]).is_success
        assert b.post(C+"/open",headers={"X-Invite":issued["invitation"]}).status_code==410


def test_catalog_public_projection_and_stock(db,monkeypatch):
    from backend.consult import public_card
    from backend.checkout import demo_catalog
    from types import SimpleNamespace
    import json
    from pathlib import Path
    assets=json.loads((Path(__file__).resolve().parents[1]/"frontend/products.json").read_text(encoding="utf8"))
    for row in demo_catalog().rows:
        item=public_card(row)
        assert set(item)=={"tile","title","description"}
        assert item["tile"]==assets[row["id"]]["tile"]
        assert not any(w in str(item).lower() for w in ("$","usd","price","score","budget","synthetic:"))
    with TestClient(app) as a:
        path,v,p=start(a)
        row=next(x for x in demo_catalog().rows if x["id"]==p["product_id"])
        monkeypatch.setattr("backend.checkout.demo_catalog",lambda:SimpleNamespace(rows=[dict(row,inventory_simulated=0)]))
        assert a.post(PAY+"confirm",json=dict(p,fulfillment="delivery")).status_code==409
        assert not a.get(path).json()["gifts"]


def test_planned_then_given(db):
    with TestClient(app) as a:
        path,v,p=start(a)
        a.post(PAY+"confirm",json=dict(p,fulfillment="delivery")).raise_for_status()
        gift=a.get(path).json()["gifts"][0]
        assert gift["status"]=="planned"
        assert a.post(LAB+"init",json={}).json()["remaining"]>0
        a.put(path+"/gifts/"+gift["id"],json=dict(status="given",product_id=gift["product_id"],
            description=gift["description"],day=gift["day"])).raise_for_status()
        a.post(M+"/start",json={"recipient":gift["recipient"]}).raise_for_status()
        assert a.post(LAB+"init",json={}).json()["remaining"]==239
