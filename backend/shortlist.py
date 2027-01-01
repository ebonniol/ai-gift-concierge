"""Phase 4 decision layer. No simulated utility or oracle enters this module."""
from functools import lru_cache
from itertools import combinations
from typing import Literal

import numpy as np
from pydantic import Field, model_validator

from backend.conversation import Model, ShoppingSession
from backend.recommend import (ATTRS, Catalog, Engine, Feedback, Profile, Settings,
                               combine, components, feasible, root)


class Controls(Model):
    stop: Literal["fixed","ranking","preference","confidence","hybrid"] = "hybrid"
    minimum: int = Field(5, ge=1, le=60)
    maximum: int = Field(15, ge=1, le=60)
    window: int = Field(2, ge=1, le=10)
    evidence: float = Field(2, ge=0, le=60)
    positives: int = Field(2, ge=1, le=60)
    change: float = Field(.32, ge=0, le=3)
    uncertainty: float = Field(.40, ge=0, le=1)
    initialization: Literal["existing","confidence","confirmed","decay"] = "decay"
    influence: float = Field(1, ge=0, le=1)

    @model_validator(mode="after")
    def limits(self):
        if self.minimum > self.maximum:
            raise ValueError("minimum exceeds maximum")
        return self


class Config(Settings):
    controls: Controls = Controls()


class Optimization(Model):
    method: Literal["top","mmr","joint"] = "joint"
    diversity: float = Field(.10, ge=0, le=1)
    bonus: float = Field(.16, ge=0, le=.5)
    pool: int = Field(18, ge=3, le=40)
    similarity: Literal["mixed","category","lexical"] = "mixed"


@lru_cache(maxsize=4)
def similarities(cat: Catalog):
    rows = cat.rows
    def jaccard(groups):
        labels = sorted(set.union(*groups))
        x = np.array([[k in group for k in labels] for group in groups],float)
        common = x@x.T
        counts = x.sum(axis=1)
        return common/np.maximum(1,counts[:,None]+counts-common)
    category = jaccard([set(p["interests"]) for p in rows])
    paths = jaccard([set(p["paths"]) for p in rows])
    attrs = jaccard([{k for k in ATTRS if p[k]} for p in rows])
    vocab = sorted(cat.idf)
    tf = np.array([[d.get(k,0) for k in vocab] for d in cat.docs])
    lexical = np.clip(tf@tf.T,0,1)
    price = np.array([p["simulated_price_minor"] for p in rows],float)
    closeness = np.minimum.outer(price,price)/np.maximum.outer(price,price)
    mixed = .20*category+.15*paths+.15*attrs+.40*lexical+.10*closeness
    mixed[cat.families[:,None]==cat.families] = 1
    return {"mixed":mixed,"category":category,"lexical":lexical}


@lru_cache(maxsize=128)
def triples(size: int):
    return np.array(list(combinations(range(size),3)),dtype=int).T


def optimize(cat: Catalog, eligible, scores, feedback, opt: Optimization):
    """Input scores are exploitation indices. Exclude repeated families in all arms."""
    relevance = .5+.5*np.tanh(2*(scores-.5))
    bonus = np.where(feedback==2,opt.bonus,np.where(feedback==1,.08,0))
    quality = (relevance+bonus)/(1+max(.08,opt.bonus))
    ids = np.flatnonzero(eligible)
    order = ids[np.argsort(-quality[ids],kind="stable")]
    families = cat.families
    leaders = list(dict.fromkeys(families[order]))
    reps = {}
    for i in order:
        reps.setdefault(families[i],int(i))
    # Keep variants for exact comparison. Reserve space for at least three families.
    pool = list(dict.fromkeys([reps[f] for f in leaders[:3]]+
                               [int(i) for i in order if feedback[i]>0]+order.tolist()))[:opt.pool]
    pool.sort(key=lambda i:(-quality[i],i))
    sim = similarities(cat)[opt.similarity]
    d = opt.diversity
    selected = list(reps.values())[:3]
    if opt.method=="mmr":
        selected = []
        candidates = pool
        while candidates and len(selected)<3:
            i = max(candidates,key=lambda j:(1-d)*quality[j]-d*max((sim[j,k] for k in selected),default=0))
            selected.append(i)
            candidates = [j for j in candidates if families[j]!=families[i]]
    elif opt.method=="joint" and len(leaders)>=3:
        a,b,c = np.asarray(pool)[triples(len(pool))]
        valid = (families[a]!=families[b]) & (families[b]!=families[c]) & (families[a]!=families[c])
        value = (1-d)*(quality[a]+quality[b]+quality[c])/3
        for left,right in ((a,b),(b,c),(a,c)):
            pair = sim[left,right]
            value += d*(1-pair-.25*np.maximum(0,pair-.65))/3
        best = np.argmax(np.where(valid,value,-np.inf))
        selected = [int(x[best]) for x in (a,b,c)]
    return selected, relevance, bonus, quality, sim


def stop_reason(history, cfg: Controls):
    m = history[-1]
    if m["families"]<3:
        return "insufficient_feasible_products"
    if m["exhausted"]:
        return "candidate_exhaustion"
    if m["step"]>=cfg.maximum:
        return "maximum_interactions"
    if cfg.stop=="fixed" or m["step"]<max(cfg.minimum,cfg.window,2):
        return None
    if m["positive"]<cfg.positives or m["evidence"]<cfg.evidence:
        return None
    recent = history[-cfg.window:]
    ranking = all(x["overlap"]>=2/3 and x["jaccard"]>=.6 and x["movement"]<=2 for x in recent)
    preference = all(x["distance"]<=cfg.change and x["cosine"]>=.92 for x in recent)
    confidence = (m["uncertainty"]<=cfg.uncertainty and m["robustness"]>=2/3 and
                  m["gap"]>=.005 and m["coverage"]>=.5)
    if cfg.stop=="ranking" and ranking:
        return "stable_recommendations"
    if ((cfg.stop=="preference" and preference) or (cfg.stop=="confidence" and confidence)
            or (cfg.stop=="hybrid" and ranking and (preference or confidence))):
        return "sufficient_evidence"
    return None


class Discovery(Engine):
    def __init__(self, cat: Catalog, session: ShoppingSession, cfg: Config, profile: Profile | None = None):
        if cat.reviewed:
            raise ValueError("Phase 4 uses fictional products only")
        profile = profile or Profile()
        super().__init__(cat,session,cfg,profile)
        self.session, self.profile = session,profile
        self.controls = cfg.controls
        self.pool = self.valid.copy()
        self.votes = np.zeros(len(cat.rows),int)
        self.mass = 0.
        self.revision = 0
        self.finished = None
        self.decision_log = []
        self.selected = None
        self.history = []
        self.previous = []
        self.previous_w = self.model.weights().copy()
        self.targets = {root(q.topic) for q in session.request.recipient.preferences if q.polarity=="positive"}
        self.observed = set()
        self.initial = self.base.copy()
        self.anchor = self.initial.copy()
        self.strength = 1.
        if self.controls.initialization!="existing" and cfg.ranking in ("hybrid","content"):
            stripped = session.model_copy(deep=True)
            prefs = stripped.request.recipient.preferences
            self.strength = float(np.mean([q.confidence for q in prefs])) if prefs else 0.
            stripped.request.recipient.preferences = []
            self.anchor = combine(components(cat,stripped,profile,cfg),cfg,self.rng)
            if self.controls.initialization=="confirmed" and (profile.likes or profile.dislikes):
                self.strength *= .45
            self.strength *= self.controls.influence
            self.refresh()
        self.measure()

    def refresh(self):
        factor = self.strength
        if self.controls.initialization=="decay" and self.cfg.learner!="none":
            factor /= 1+(1-self.strength)*self.mass
        self.base = self.anchor+factor*(self.initial-self.anchor)

    def measure(self):
        w = self.model.weights()
        delta = w-self.previous_w
        norm = np.linalg.norm(w)*np.linalg.norm(self.previous_w)
        cosine = float(np.clip(w@self.previous_w/norm,-1,1)) if norm else 0.
        scores = self.scores()
        ids = np.flatnonzero(self.pool)
        ordered = ids[np.argsort(-scores[ids],kind="stable")].tolist()
        current = ordered[:5]
        prior = self.previous
        union = set(current)|set(prior)
        movement = sum(abs((prior.index(i) if i in prior else 5)-(current.index(i) if i in current else 5))
                       for i in union)/max(1,len(union))
        top = current[:3]
        # Perturbations do not advance the exploration RNG.
        rng = np.random.default_rng(self.cfg.seed+70000)
        robust = []
        for perturb in rng.normal(0,.04,(4,len(w))):
            shifted = scores[ids]+self.x[ids]@perturb
            robust.append(len(set(top)&set(ids[np.argsort(-shifted)[:3]]))/3)
        a,b = self.model.a,self.model.b
        variance = 4*a*b/((a+b)**2*(a+b+1)) if self.cfg.learner=="beta" else 1/(1+self.model.evidence)
        uncertainty = float(np.mean(np.sqrt((self.x[top]**2)@variance))) if top else 1.
        self.history.append(dict(step=self.step,positive=int(sum(self.votes>0)),evidence=self.mass,
            families=len(set(self.cat.families[ids])),exhausted=not self.available.any(),
            overlap=len(set(top)&set(prior[:3]))/3,jaccard=len(set(current)&set(prior))/max(1,len(union)),
            movement=movement,distance=float(np.linalg.norm(delta)),cosine=cosine,
            gap=float(scores[current[2]]-scores[current[3]]) if len(current)>3 else 0.,
            uncertainty=uncertainty,robustness=float(np.mean(robust)),
            coverage=len(self.observed & self.targets)/len(self.targets) if self.targets else 1.))
        self.previous_w,self.previous = w.copy(),current

    def record(self,f: Feedback,sid: str):
        if self.finished is not None:
            raise ValueError("Continue before submitting feedback")
        i = self.pending
        event = super().record(f,sid)
        self.votes[i] = {"like":1,"super_like":2,"pass":-1}[f.action]
        if f.action=="pass":
            family = self.cat.families==self.cat.families[i]
            if f.reason in ("owned","similar","style","category"):
                self.pool[family] = False
            elif f.reason=="price":
                price = self.cat.rows[i]["simulated_price_minor"]
                for j in np.flatnonzero(family):
                    if self.cat.rows[j]["simulated_price_minor"]>=price:
                        self.pool[j] = False
            self.pool[i] = False
        if event.reward:
            self.observed.update(self.cat.rows[i]["interests"])
        self.mass += abs(event.reward)
        self.refresh()
        self.revision += 1
        self.measure()
        return event

    def status(self):
        reason = stop_reason(self.history,self.controls)
        return dict(**self.history[-1],reason=reason,recommended=bool(reason))

    def finish(self,opt: Optimization, manual=True):
        # Revalidate every candidate against the current request before presentation.
        mask = self.pool.copy()
        for i in np.flatnonzero(mask):
            mask[i] = not feasible(self.cat.rows[i],self.session,self.profile)
        ids,rel,bonus,quality,sim = optimize(self.cat,mask,self.scores(),self.votes,opt)
        items = []
        for i in ids:
            p = self.cat.rows[i]
            differences = [f"{self.cat.rows[j]['title']} ({self.cat.rows[j]['interests'][0]}, "
                           f"${self.cat.rows[j]['simulated_price_minor']/100:.2f})" for j in ids if i!=j]
            facts = [f"Simulated price ${p['simulated_price_minor']/100:.2f} meets the current price limits.",
                     f"Inferred category: {p['interests'][0]}. Design: {self.cat.families[i]}."]
            for q in self.session.request.recipient.preferences:
                if q.polarity=="positive" and root(q.topic) in p["interests"]:
                    facts.append(f"Inferred match to {q.origin} interest in {q.topic}.")
            if self.votes[i]>0:
                facts.append("You super-liked this." if self.votes[i]==2 else "You liked this.")
            if p["occasion"] and p["occasion"]==self.session.request.occasion.kind:
                facts.append(f"Rule suggests {p['occasion']} suitability.")
            if self.cat.trend[i] is not None:
                facts.append(f"Simulated {self.cat.scenarios[i]} signal {self.cat.trend[i]:.2f}.")
            if differences:
                facts.append("Different design from "+", ".join(differences)+".")
            diversity = float(np.mean([1-sim[i,j] for j in ids if j!=i])) if len(ids)>1 else None
            items.append(dict(id=p["id"],title=p["title"],price=p["simulated_price_minor"],
                              relevance=float(rel[i]),bonus=float(bonus[i]),quality=float(quality[i]),
                              diversity=diversity,explanation=" ".join(facts)))
        self.finished = dict(items=items,method=opt.method,reason="manual_request" if manual else self.status()["reason"],
                             limitation=None if len(ids)==3 else "Fewer than three distinct feasible families remain. No constraints were relaxed.")
        self.selected = None
        self.log("finish",dict(method=opt.method,reason=self.finished["reason"],
                               ids=[p["id"] for p in items]))

    def log(self,action,detail):
        self.revision += 1
        self.decision_log.append(dict(action=action,detail=detail,at_swipe=self.step,
                                      suggested=self.status()["reason"],revision=self.revision))
