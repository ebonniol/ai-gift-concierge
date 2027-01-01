import numpy as np
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.conversation import ShoppingSession
from backend.recommend import Feedback, Profile, demo_catalog
from backend.shortlist import Controls, Config, Discovery, Optimization, optimize, stop_reason
from scripts.phase4_sim import audit


def experiment(**kwargs):
    return Discovery(demo_catalog(),ShoppingSession(),Config(controls=Controls(**kwargs)))


def vote(e,action="like",reason=None):
    i=e.choose()
    e.record(Feedback(product_id=e.cat.rows[i]["id"],action=action,reason=reason),"test")
    return i


def test_minimum_and_maximum():
    e=experiment(minimum=4,maximum=6)
    vote(e,"super_like")
    assert not e.status()["recommended"]
    for _ in range(4):
        vote(e,"pass","price")
    assert e.mass==1 and not e.status()["recommended"]
    vote(e,"pass","price")
    assert e.status()["reason"]=="maximum_interactions"


@pytest.mark.parametrize("strategy",["ranking","preference","confidence","hybrid"])
def test_stability(strategy):
    h=dict(exhausted=False,families=8,step=5,evidence=3,positive=3,overlap=1,jaccard=1,
           movement=0,distance=.01,cosine=.99,uncertainty=.2,coverage=1,gap=.1,robustness=1)
    cfg=Controls(stop=strategy)
    assert stop_reason([h,h],cfg)
    assert not stop_reason([h,h|{"positive":0}],cfg)
    assert not stop_reason([h,h|{"step":4}],cfg)
    assert not stop_reason([h,h|{"distance":1,"jaccard":0,"uncertainty":1}],cfg)


def test_pool_reasons_and_revalidation():
    e=experiment()
    passed=vote(e,"pass","owned")
    assert not e.pool[e.cat.families==e.cat.families[passed]].any()
    liked=vote(e,"super_like")
    assert e.pool[liked] and not e.available[liked]
    e.session.request.constraints.maximum=1
    e.finish(Optimization())
    assert e.finished["items"]==[] and e.finished["limitation"]
    e=experiment()
    e.pending=max(range(len(e.cat.rows)),key=lambda i:e.cat.rows[i]["simulated_price_minor"])
    i=vote(e,"pass","price")
    assert not e.pool[i] and e.pool[e.cat.families==e.cat.families[i]].any()


@pytest.mark.parametrize("method",["top","mmr","joint"])
def test_families_and_likes(method):
    e=experiment()
    i=vote(e,"like")
    j=vote(e,"super_like")
    e.pool[:]=False
    e.pool[[i,j]]=True
    e.finish(Optimization(method=method))
    assert len(e.finished["items"])==2 and e.finished["limitation"]
    assert all(x["bonus"]>0 for x in e.finished["items"])
    e.available[:]=False
    e.pool[:]=True
    assert e.status()["step"]==2
    e.measure()
    assert e.status()["reason"]=="candidate_exhaustion"
    args=(e.cat,e.pool,e.scores(),e.votes,Optimization(method=method))
    ids=optimize(*args)[0]
    assert len(set(e.cat.families[ids]))==3
    assert ids==optimize(*args)[0]


def test_changed_request_and_profile():
    cat=demo_catalog()
    s=ShoppingSession()
    s.request.constraints.maximum=2000
    profile=Profile(gifts=[cat.rows[1]["id"]])
    e=Discovery(cat,s,Config(),profile)
    assert not e.pool[1]
    e.finish(Optimization())
    assert all(x["price"]<=2000 and x["id"] not in profile.gifts for x in e.finished["items"])


def test_api_lifecycle():
    with TestClient(app) as c:
        a,b=[{"X-Session":c.post("/api/sessions").json()["token"]} for _ in range(2)]
        url="/api/recommendations/"
        def post(route,body,headers=a):
            return c.post(url+route,json=body,headers=headers)
        def version(state):
            return {k:state[k] for k in ("run_id","revision")}
        start=post("init",{}).json()
        assert not c.get(url+"status",headers=a).json()["recommended"]
        assert post("shortlist",version(start)).status_code==409
        manual=post("finish",version(start)).json()
        assert manual["shortlist"]["reason"]=="manual_request"
        picked=version(manual)|{"product_id":manual["shortlist"]["items"][0]["id"]}
        post("init",{},b)
        assert post("select",picked,b).status_code==409
        assert post("finish",version(start)).status_code==409
        selected=post("select",picked).json()
        assert selected["selected"]==picked["product_id"]
        assert post("select",picked).status_code==409
        resume=post("continue",version(selected)).json()
        assert resume["next"]==start["next"] and resume["shortlist"] is None
        assert post("select",version(resume)|{"product_id":picked["product_id"]}).status_code==409
        swipe=version(resume)|{"action":"like","product_id":resume["next"]["id"]}
        assert post("swipe",swipe).status_code==200
        assert post("swipe",swipe).status_code==409
        c.post("/api/messages",headers=a,json={"text":"actually under $1"})
        assert post("continue",version(selected)).status_code==409
        new=post("init",{}).json()
        assert new["status"]["reason"]=="insufficient_feasible_products"
        assert post("shortlist",version(new)).json()["shortlist"]["items"]==[]


def test_simulation():
    def result():
        row=next(audit(12003))[1]
        row.pop("ms")
        return row
    assert result()==result()
    assert next(audit(12001,stress="two"))[1]["count"]==2
    assert next(audit(12001,stress="empty"))[1]["count"]==0


def test_revision_reset_and_manual_override():
    with TestClient(app) as c:
        c.headers["X-Session"]=c.post("/api/sessions").json()["token"]
        url="/api/recommendations/"
        state=c.post(url+"init",json={"controls":{"minimum":2,"maximum":2}}).json()
        def ver():
            return {k:state[k] for k in ("run_id","revision")}
        first=ver()
        for _ in range(2):
            state=c.post(url+"swipe",json=dict(**ver(),action="like",product_id=state["next"]["id"])).json()
        assert state["status"]["reason"]=="maximum_interactions"
        state=c.post(url+"shortlist",json=ver()).json()
        assert state["shortlist"]["reason"]=="maximum_interactions"
        assert state["shortlist"]["method"]=="mmr"
        assert c.post(url+"reset",json=first).status_code==409
        state=c.post(url+"continue",json=ver()).json()
        assert state["next"] and len(state["history"])==2
        assert c.post(url+"reset",json=ver()).status_code==200
        assert c.get(url+"status").status_code==409


def test_nonadaptive_scores_stay_fixed():
    from scripts.phase4_sim import trajectory
    e,states,*_=trajectory(12001,"static")
    assert e.step==25 and np.array_equal(states[0][1],states[-1][1])
