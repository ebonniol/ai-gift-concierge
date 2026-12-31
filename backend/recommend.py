"""Phase 3 local recommendation primitives. No catalog records leave this module via file writes."""
from collections import Counter
from datetime import timedelta, datetime, timezone
from functools import lru_cache
import json
import math
from pathlib import Path
import re
from typing import Literal, Protocol

import numpy as np
from pydantic import Field, model_validator

from backend.conversation import Model, ShoppingSession, TOPICS
from scripts.closeout import eligibility
from scripts.trends import START, fixtures, fresh, Observation

VERSION = "gift-v3.1"
ATTRS = ("practicality", "sentimentality", "novelty", "entertainment", "personalization")
SCENARIOS = ("viral", "stable", "seasonal", "decline", "spike", "missing")
Action = Literal["pass", "like", "super_like"]
Reason = Literal["price", "owned", "style", "category", "occasion", "similar", "other"]
Policy = Literal["random", "greedy", "epsilon", "ucb", "thompson"]


class Profile(Model):
    likes: list[str] = []
    dislikes: list[str] = []
    gifts: list[str] = []


class ProfileReader(Protocol):
    def confirmed(self, recipient_id: str) -> Profile: ...


class Settings(Model):
    learner: Literal["fixed", "beta", "logistic", "none"] = "beta"
    policy: Policy = "epsilon"
    ranking: Literal["random", "popularity", "content", "hybrid"] = "hybrid"
    encoding: Literal["one", "multi", "text", "hybrid"] = "hybrid"
    seed: int = Field(default=41, ge=0, le=2**31)
    rate: float = Field(default=0.8, gt=0, le=5)
    ridge: float = Field(default=0.015, ge=0, le=0.2)
    prior: float = Field(default=1, gt=0.01, le=50)
    epsilon: float = Field(default=.15, ge=0, le=1)
    optimism: float = Field(default=.3, ge=0, le=2)
    trend: float = Field(default=.06, ge=0, le=.15)
    positive: float = Field(default=.7, gt=0, le=1)
    super_reward: float = Field(default=1, gt=0, le=1)
    negative: float = Field(default=.55, gt=0, le=1)
    preference: float = Field(default=.46, ge=0, le=1)
    semantic: float = Field(default=.22, ge=0, le=1)
    occasion: float = Field(default=.12, ge=0, le=1)
    popularity: float = Field(default=.12, ge=0, le=1)
    novelty: float = Field(default=.08, ge=0, le=1)


class Feedback(Model):
    product_id: str
    action: Action
    reason: Reason | None = None

    @model_validator(mode="after")
    def validate_reason(self):
        if self.reason and self.action != "pass":
            raise ValueError("Reasons apply only to passes")
        return self


class SwipeEvent(Feedback):
    session_id: str
    timestamp: datetime
    policy: Policy
    version: str = VERSION
    rank: int
    score: float
    reward: float
    position: int


def reward(f: Feedback, cfg: Settings) -> float:
    if f.action != "pass":
        return cfg.super_reward if f.action == "super_like" else cfg.positive
    return -cfg.negative * {"price": 0, "owned": 0, "similar": 0, "occasion": 0,
                            "category": 1, "style": 1, "other": .35}.get(f.reason, .5)


def root(term: str) -> str:
    return TOPICS.get(term.lower(), term.title())


def feasible(p: dict, s: ShoppingSession, profile: Profile, reviewed=False) -> list[str]:
    r = s.request
    c = r.constraints
    issues = []
    gate = eligibility(p)
    if not gate["eligible"] and not (reviewed and not p["synthetic"] and not gate["flags"]):
        issues.append("eligibility")
    if set(r.uncertain) & {"amount", "delivery", "conflict"}:
        issues.append("clarification")
    price = p.get("simulated_price_minor") if p["synthetic"] else p.get("historical_sale_minor")
    if p.get("currency") != "USD" or not price or price < (c.minimum or 0) or (c.maximum is not None and price > c.maximum):
        issues.append("budget")
    if (p.get("inventory_simulated") or 0) <= 0:
        issues.append("stock")
    days = p.get("delivery_days_simulated")
    if c.deadline and (days is None or (c.deadline-s.today).days < days):
        issues.append("delivery")
    if set(map(root, c.excluded)) & set(p["interests"]) or any(x.casefold() in p["title"].casefold().split() for x in c.excluded):
        issues.append("exclusion")
    if c.requested and not set(map(root, c.requested)) & set(p["interests"]):
        issues.append("category")
    if {p["id"].casefold(), p["title"].casefold()} & {x.casefold() for x in profile.gifts+r.recipient.owned+r.recipient.previous_gifts}:
        issues.append("ownership")
    return issues


def signal(row: Observation, now: datetime, reliability: float) -> float | None:
    v = fresh(row, now, timedelta(hours=48))
    if v is None or not row.synthetic or row.normalization != "fixed 0-100" or not 0 <= reliability <= 1:
        return None
    decay = 2**(-(now-row.at).total_seconds()/86400)
    return .5+(min(1, v/100)-.5)*decay*row.confidence*reliability


def tokens(text: str) -> list[str]:
    return [w.removesuffix("s") for w in re.findall("[a-z0-9]+", text.lower())]


def family(title: str) -> str:
    return re.sub(r"^(dawn|coastal|forest|midnight) ", "", title.lower())


class Catalog:
    def __init__(self, rows: list[dict], day=11, reviewed=False):
        if any(p["synthetic"] == reviewed for p in rows):
            raise ValueError("Mixed catalog modes")
        self.reviewed = reviewed
        self.rows = rows
        now = START + timedelta(days=day)
        observations = {r.topic_id:r for r in fixtures() if r.at <= now}
        docs, features, families = [], [], []
        self.pop, self.trend, self.scenarios = [], [], []
        for i, p in enumerate(rows):
            key = SCENARIOS[(i//12+i) % len(SCENARIOS)]
            self.scenarios.append(key)
            # Fictional SKU-to-series assignments only, independent of Phase 1 topic identity.
            obs = observations[key].model_copy(update={"confidence":.85})
            t = None if reviewed else signal(obs, now, .9)
            pop = None if reviewed or i%13 == 0 else (i*37 % 101)/100
            self.pop.append(pop)
            self.trend.append(t)
            families.append(family(p["title"]))
            docs.append(tokens(" ".join([p["title"], *p["paths"], p.get("description") or ""])))
            price = p["historical_sale_minor" if reviewed else "simulated_price_minor"]
            values = {"root:"+p["interests"][0]:1., "band:"+p["band"]:1.,
                      **{"tag:"+x:1. for x in p["interests"]}, **{"path:"+x:1. for x in p["paths"]}}
            for k in ATTRS:
                values[k if p.get(k) else "unknown:"+k] = 1.
            for k in ("occasion", "orientation", "brand", "quality"):
                values[k+":"+str(p.get(k) or "unknown")] = 1.
            for k,v in [("price", min(price/20000,1) if price else None), ("popularity",pop), ("trend",t)]:
                values[k if v is not None else "unknown:"+k] = v if v is not None else 1.
            features.append(values)
        self.sparse = features
        self.names = sorted({k for x in features for k in x})
        self.matrix = np.array([[x.get(k,0) for k in self.names] for x in features], dtype=float)
        self.families = np.array(families)
        df = Counter(word for doc in docs for word in set(doc))
        self.idf = {k:1+math.log((1+len(rows))/(1+n)) for k,n in df.items()}
        self.docs = [self.vector(d) for d in docs]

    def vector(self, doc: list[str]) -> dict:
        v = {w:n*self.idf[w] for w,n in Counter(doc).items() if w in self.idf}
        norm = math.sqrt(sum(x*x for x in v.values())) or 1
        return {k:x/norm for k,x in v.items()}


@lru_cache(maxsize=1)
def demo_catalog() -> Catalog:
    path = Path(__file__).resolve().parents[1]/"data/fixtures/demo.json"
    return Catalog(json.loads(path.read_text(encoding="utf8")))


def components(cat: Catalog, s: ShoppingSession, profile: Profile, cfg: Settings) -> dict:
    r = s.request
    prefs = [(q.topic, q.confidence*(1 if q.polarity=="positive" else -1)) for q in r.recipient.preferences]
    prefs += [(x,1.) for x in profile.likes+r.constraints.requested]+[(x,-1.) for x in profile.dislikes]
    query = cat.vector(tokens(" ".join(x for x,w in prefs if w>0)))
    concepts = cat.vector(tokens(" ".join(root(x) for x,w in prefs if w>0)))
    result = []
    for p,doc in zip(cat.rows, cat.docs):
        match = p["interests"][:1] if cfg.encoding == "one" else p["interests"]
        strength = [w for x,w in prefs if root(x) in match]
        score = .5+.5*min(strength) if strength else .5
        cosine = sum(v*doc.get(k,0) for k,v in query.items()) if query else .5
        if concepts and cfg.encoding == "hybrid":
            concept_match = sum(v*doc.get(k,0) for k,v in concepts.items())
            cosine = .5*cosine+.5*concept_match if query else concept_match
        occ = float(p["occasion"] == r.occasion.kind) if p["occasion"] and r.occasion.kind else .5
        result.append([score, cosine, occ, float(p["novelty"]) if p["novelty"] is not None else .5])
    a = np.array(result).T
    return dict(preference=a[0], semantic=a[1], occasion=a[2], novelty=a[3],
                popularity=np.array([.5 if v is None else v for v in cat.pop]),
                trend=np.array([.5 if v is None else v for v in cat.trend]))


def combine(parts: dict, cfg: Settings, rng) -> np.ndarray:
    if cfg.ranking == "random":
        return rng.random(len(parts["trend"]))
    if cfg.ranking == "popularity":
        return parts["popularity"].copy()
    keys = ["preference", "semantic"]
    if cfg.ranking == "hybrid":
        keys += ["occasion", "novelty", "popularity"]
    if cfg.encoding in ("one", "multi"):
        keys.remove("semantic")
    if cfg.encoding == "text":
        keys.remove("preference")
    total = sum(getattr(cfg,k) for k in keys)
    base = sum(parts[k]*getattr(cfg,k) for k in keys)/total if total else np.full_like(parts["trend"],.5)
    return np.clip(base+(cfg.trend*(2*parts["trend"]-1) if cfg.ranking=="hybrid" else 0),0,1)


class Learner:
    def __init__(self, cfg: Settings, size: int):
        self.cfg = cfg
        self.a = np.full(size, cfg.prior, dtype=float)
        self.b = self.a.copy()
        self.w = np.zeros(size)
        self.evidence = np.zeros(size)

    def weights(self):
        return (self.a-self.b)/(self.a+self.b) if self.cfg.learner=="beta" else self.w

    def update(self, x, y: float):
        c = self.cfg
        if not y or c.learner == "none":
            return
        credit = x/max(x.sum(),1.)
        self.a += credit*max(y,0)
        self.b += credit*max(-y,0)
        self.evidence += x*x
        if c.learner == "fixed":
            self.w = np.clip(self.w+c.rate*y*x,-1,1)
        elif c.learner == "logistic":
            prob = 1/(1+math.exp(-float(np.clip(self.w@x,-30,30))))
            self.w += c.rate*(abs(y)*(float(y>0)-prob)*x-c.ridge*self.w)


class Engine:
    def __init__(self, cat: Catalog, s: ShoppingSession, cfg: Settings, profile: Profile | None = None):
        self.cat, self.cfg = cat, cfg
        profile = profile or Profile()
        self.rng = np.random.default_rng(cfg.seed)
        reasons = [feasible(p,s,profile,cat.reviewed) for p in cat.rows]
        self.blocked = Counter(v for row in reasons for v in row)
        self.valid = np.array([not x for x in reasons], dtype=bool)
        self.available = self.valid.copy()
        self.parts = components(cat,s,profile,cfg)
        self.base = combine(self.parts,cfg,self.rng)
        # Learn only on actionable features, never on missingness or a trend proxy.
        cols = [j for j,k in enumerate(cat.names) if k.startswith(("tag:", "path:", "band:")) or k in ATTRS]
        self.names = [cat.names[j] for j in cols]+["context"]
        self.x = np.column_stack((cat.matrix[:,cols], self.parts["preference"]))
        self.x /= np.maximum(np.linalg.norm(self.x,axis=1,keepdims=True),1)
        self.model = Learner(cfg,len(self.names))
        self.step = 0
        self.pending = None
        self.events: list[SwipeEvent] = []

    def scores(self):
        delta = self.x@self.model.weights()
        if self.cfg.learner == "logistic":
            delta = np.tanh(delta/2)
        return self.base + .55*delta

    def choose(self) -> int | None:
        if self.pending is not None:
            return self.pending
        ids = np.flatnonzero(self.available)
        if not len(ids):
            return None
        cfg, m = self.cfg, self.model
        if cfg.policy == "random" or (cfg.policy=="epsilon" and self.rng.random()<cfg.epsilon):
            i = self.rng.choice(ids)
        else:
            values = self.scores()
            if cfg.policy=="ucb":
                values += cfg.optimism*np.sqrt((self.x**2)@(1/(1+m.evidence))*math.log(self.step+2))
            if cfg.policy=="thompson":
                values += cfg.optimism*(self.x@(2*(self.rng.beta(m.a,m.b)-m.a/(m.a+m.b))))
            i = ids[np.argmax(values[ids])]
        self.pending = int(i)
        return self.pending

    def apply(self, i: int, y: float):
        if self.pending != i or not self.available[i]:
            raise ValueError("Unexpected or repeated product")
        self.model.update(self.x[i],y)
        self.available[self.cat.families==self.cat.families[i]] = False
        self.pending = None
        self.step += 1

    def record(self, f: Feedback, sid: str) -> SwipeEvent:
        i = self.pending
        if i is None or f.product_id != self.cat.rows[i]["id"]:
            raise ValueError("Stale or duplicate swipe")
        values = self.scores()
        event = SwipeEvent(**f.model_dump(), session_id=sid, timestamp=datetime.now(timezone.utc),
                           policy=self.cfg.policy, position=self.step+1, reward=reward(f,self.cfg),
                           rank=1+int(np.sum(self.available & (values>values[i]))), score=float(values[i]))
        self.apply(i,event.reward)
        self.events.append(event)
        return event
