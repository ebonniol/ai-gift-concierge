from datetime import timedelta
import numpy as np
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.main import app
from backend.conversation import ConversationMessage, ShoppingSession, turn
from backend.recommend import Catalog, Engine, Feedback, Profile, Settings, Learner, demo_catalog, feasible, reward, signal
from scripts.benchmark import run
from scripts.trends import fixtures


def session(text):
    return turn(ShoppingSession(), ConversationMessage(text=text))


def test_matrix():
    cat = demo_catalog()
    assert cat.names == sorted(cat.names)
    assert 0 <= cat.matrix.min() <= cat.matrix.max() <= 1
    assert {"unknown:popularity","unknown:trend"} <= set(cat.names)
    e = Engine(cat,ShoppingSession(),Settings())
    assert np.allclose(np.linalg.norm(e.x,axis=1),1)
    assert e.parts["popularity"][0] == .5 and cat.pop[0] is None
    assert np.array_equal(cat.matrix, Catalog(cat.rows).matrix)
    assert all(abs(sum(v*v for v in doc.values())-1)<1e-8 for doc in cat.docs)


def test_filters():
    p = demo_catalog().rows[0]
    for text,reason in [("under $10","budget"),("at least $100","budget"),("by tomorrow","delivery"),
                        ("She already owns a portable mini projector","ownership"),("Nothing involving technology","exclusion")]:
        assert reason in feasible(p,session(text),Profile())
    assert "stock" in feasible(p | {"inventory_simulated":0},ShoppingSession(),Profile())
    assert "ownership" in feasible(p,ShoppingSession(),Profile(gifts=[p["id"]]))
    assert "eligibility" in feasible(p | {"synthetic":False},ShoppingSession(),Profile())
    assert Engine(demo_catalog(),session("only books but no books"),Settings()).choose() is None


def test_rewards():
    def val(action, reason=None):
        return reward(Feedback(product_id="x",action=action,reason=reason),Settings())
    assert val("pass","style") < val("pass") < 0 < val("like") < val("super_like")
    for reason in ("price","owned","occasion","similar"):
        assert val("pass",reason)==0
    with pytest.raises(ValidationError):
        val("like","price")
    with pytest.raises(ValidationError):
        Settings(trend=.16)


@pytest.mark.parametrize("name", ["fixed","beta","logistic"])
def test_stability(name):
    m = Learner(Settings(learner=name, rate=5, ridge=0),3)
    x = np.array([.6,0,.8])
    m.update(x,0)
    assert not m.weights().any()
    m.update(x,1.)
    assert m.weights()[0]>0 and m.weights()[1]==0
    if name=="beta":
        assert np.isclose((m.a-1).sum(),1)
    for _ in range(1000):
        m.update(x,-1)
    assert np.isfinite(m.weights()).all() and m.weights()[0]<0


@pytest.mark.parametrize("policy", ["random","greedy","epsilon","ucb","thompson"])
def test_policy_feedback(policy):
    e = Engine(demo_catalog(),ShoppingSession(),Settings(policy=policy))
    i = e.choose()
    assert e.choose()==i
    f = Feedback(product_id=e.cat.rows[i]["id"],action="pass",reason="price")
    event = e.record(f,"test")
    assert event.rank>0 and event.reward==0 and not e.model.weights().any()
    assert not e.available[e.cat.families==e.cat.families[i]].any()
    with pytest.raises(ValueError):
        e.record(f,"test")


def test_trends():
    peak = max((r for r in fixtures() if r.topic_id=="spike"),key=lambda r:r.value)
    peak = peak.model_copy(update={"confidence":1})
    assert signal(peak,peak.at,1)==1
    assert signal(peak,peak.at+timedelta(days=1),1)==.75
    assert signal(peak,peak.at+timedelta(days=3),1) is None
    assert signal(peak,peak.at,0)==.5
    for day in (5,11):
        cat = Catalog(demo_catalog().rows,day)
        for text in ("Loves technology", "Hates technology"):
            s = session(text)
            off = Engine(cat,s,Settings(trend=0))
            on = Engine(cat,s,Settings(trend=.15))
            assert np.max(abs(on.base-off.base))<=.15000001
            assert on.parts["preference"][0] == (1 if "Loves" in text else 0)
            assert on.cat.scenarios[0]=="viral"
            assert on.cat.trend[5] is None or day==5
            assert (on.base[0]>off.base[0]) == (day==11)
            assert (on.base[4]>off.base[4]) == (day==5)


def test_paired_seeds():
    first, second = run(7,{}), run(7,{})
    assert all(first[k][:-1]==second[k][:-1] and first[k][-2]==0 for k in first)


def test_routes():
    with TestClient(app) as client:
        a,b = [{"X-Session":client.post("/api/sessions").json()["token"]} for _ in range(2)]
        url = "/api/recommendations/"
        def post(path,data):
            return client.post(url+path,headers=a,json=data)
        assert post("init",{"policy":"oops"}).status_code==422
        res = post("init",{}).json()
        assert client.get(url+"state",headers=b).status_code==409
        assert client.get(url+"ranked",headers=a).json()
        assert client.get(url+"next",headers=a).json()["next"]==res["next"]
        body = dict(run_id=res["run_id"],product_id=res["next"]["id"],action="super_like")
        changed = post("swipe",body).json()
        assert len(changed["history"])==1 and changed["weights"]!=res["weights"]
        assert post("swipe",body).status_code==409
        post("reset",{})
        post("init",{})
        assert post("swipe",body).status_code==409
        client.post("/api/messages",headers=a,json={"text":"under $1"})
        assert client.get(url+"state",headers=a).status_code==409
        assert post("init",{}).json()["empty"]["counts"]["budget"]==240
        client.post("/api/reset",headers=a)
        assert client.get(url+"next",headers=a).status_code==409


def test_regressions():
    assert session("She is graduating").request.occasion.kind=="graduation"
    s = session("Loves photograpy, rock climbing and reads sci-fi")
    assert {q.topic for q in s.request.recipient.preferences}=={"photography","climbing","reading"}
    assert session("He cannot stand coffee").request.recipient.preferences[0].polarity=="negative"
    assert session("Spend fifty dollars").request.constraints.maximum==5000
    assert session("Next week sometime").result.clarification.field=="delivery"
    assert session("I gave him a watch last year").request.recipient.previous_gifts==["watch"]
