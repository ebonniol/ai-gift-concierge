from datetime import date

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.main import app
from backend.conversation import (
    ShoppingSession, ShoppingConstraints, RecipientProfile, ConversationMessage,
    MockProvider, turn, ExtractionResult, GiftRequest, ExtractedIntent,
)
from scripts.catalog import demo
from scripts.closeout import eligibility


def run(*messages):
    s = ShoppingSession(today=date(2026, 12, 30))
    for message in messages:
        s = turn(s, ConversationMessage(text=message))
    return s


def test_profile_and_constraints():
    with pytest.raises(ValidationError):
        RecipientProfile(age_range=(30, 10))
    for invalid in ({"maximum": -1}, {"maximum": 1, "minimum": 2}, {"currency": "EUR"}):
        with pytest.raises(ValidationError):
            ShoppingConstraints(**invalid)
    s = run("Birthday for my mom. She loves cooking and gardening, but she already has a lot of kitchen equipment. Ideally under $50, by next Friday.")
    assert s.request.recipient.relationship == "mother"
    assert s.request.recipient.owned == ["kitchen equipment"]
    assert s.request.possible_categories == ["Gardening", "Kitchen"]
    assert s.request.constraints.maximum == 5000
    assert s.request.constraints.deadline == date(2027, 1, 1)
    assert s.request.occasion.kind == "birthday"


def test_context():
    s = run("For my dad", "He loves cycling and coffee", "Probably around $60",
            "Actually, I don't want cycling equipment because he already has everything.")
    assert s.request.constraints.excluded == ["cycling"]
    assert s.request.constraints.approximate
    assert [q.topic for q in s.request.recipient.preferences] == ["cycling", "coffee"]
    assert all(q.scope == "candidate" for q in s.request.recipient.preferences)
    assert run("For my mom, $40", "switch to my dad").request.constraints.maximum is None
    assert not run("She likes coffee", "remove coffee").request.recipient.preferences
    assert run("For my mom", "new shopping session").request == run("reset").request


def test_questions():
    assert run("I need a gift asap").result.clarification.field == "delivery"
    assert run("no idea", "skip").result.clarification is None
    assert run("between $70 and $20").result.clarification.field == "amount"
    assert run("only books but no books").result.clarification.field == "conflict"
    assert run("only books but no books", "actually avoid books").request.constraints.requested == []
    assert run("under $30", "actually make that $55").request.constraints.maximum == 5500


def test_provider():
    fake = ExtractionResult(request=GiftRequest(style="bespoke"), intents=[ExtractedIntent(kind="discover")])
    message = ConversationMessage(text="under $22")
    s = turn(ShoppingSession(), message, MockProvider(fake.model_dump_json()))
    assert s.request.style == "bespoke" and s.result.method == "provider"
    for raw in ["not JSON", '{"request":{},"intents":[]}', '{"command":"execute"}']:
        s = turn(ShoppingSession(), message, MockProvider(raw))
        assert s.result.method == "fallback" and s.request.constraints.maximum == 2200


def test_api():
    with TestClient(app) as client:
        a, b = [{"X-Session": client.post("/api/sessions").json()["token"]} for _ in range(2)]
        assert a != b
        assert client.get("/api/session", headers={"X-Session": "wrong"}).status_code == 404
        for data in [{"text":" "}, {"text":"a"*2001}, {"text":"x", "role":"assistant"}, {"other":1}]:
            assert client.post("/api/messages", headers=a, json=data).status_code == 422
        assert client.post("/api/messages", headers=a, json={"text":"My dad likes tea"}).status_code == 200
        assert not client.get("/api/session", headers=b).json()["history"]
        assert len(client.get("/api/session", headers=a).json()["history"]) == 2
        assert not client.post("/api/reset", headers=a).json()["history"]
        assert client.post("/api/extract", json={"text":"Under $15"}).json()["request"]["constraints"]["maximum"] == 1500


def test_eligibility():
    assert len({p["id"] for p in demo()}) == 240
    for title in ("Pocket knife", "Cough syrup", "Medical thermometer", "Incontinence pads", "Tobacco"):
        assert not eligibility({"title":title, "synthetic":True, "id":"test"})["eligible"]
    assert not eligibility({"title":"Book", "synthetic":False, "id":"test"})["eligible"]


def test_explicit_switch_and_conflict():
    s = run("A friend loves tea, $30", "switch to a different friend")
    assert s.request.constraints.maximum is None and not s.request.recipient.preferences
    assert run("She likes tea", "She hates tea").result.clarification.field == "conflict"
    assert run("She likes tea", "Actually she hates tea").request.recipient.preferences[0].polarity == "negative"
    assert run("Maybe coffee").request.recipient.preferences[0].origin == "inferred"
    assert run("ages 8-12").request.recipient.age_range == (8, 12)
    assert run("Birthday on 2027-01-10").request.occasion.on == date(2027, 1, 10)
