"""Paired, fictional Phase 3 experiments. Run from repository root."""
import argparse
import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from time import perf_counter

import numpy as np

from backend.conversation import RecipientPreference, ShoppingSession
from backend.recommend import Catalog, Engine, Settings, Feedback, reward, demo_catalog, Profile

BUDGETS = (5,10,15,25)
TYPES = ("focused","broad","unrelated","weak","dislike","price","owned","trend")
ROOTS = sorted({p["interests"][0] for p in demo_catalog().rows})
KEYWORDS = dict(zip(ROOTS, "painting makeup reading jewelry chess gardening decor cooking keepsakes cycling technology hiking".split()))
METRICS = "utility precision ndcg cumulative simple error positive coverage diversity violation ms".split()
OUT = Path("outputs/tables")


@lru_cache(maxsize=8)
def catalog(mode: str):
    cat = demo_catalog()
    if mode == "small":
        return Catalog(cat.rows[::2]+cat.rows[1:25:2])
    if mode == "skew":
        return Catalog([p for i,p in enumerate(cat.rows) if i<125 or i%5==0])
    return cat


def world(seed: int, cat: Catalog, quality: float):
    # Hidden utility is constructed from identities, price, design and latent tastes.
    gen = np.random.default_rng(seed)
    kind = TYPES[seed%8]
    roots = list(gen.permutation(ROOTS))
    n = len(cat.rows)
    primary = np.array([p["interests"][0] for p in cat.rows])
    price = np.array([p["simulated_price_minor"] for p in cat.rows])
    liked = roots[:{"broad":6,"unrelated":3}.get(kind,2)]
    passion = np.isin(primary,liked)
    taste = gen.random(n)
    design = np.array([p["title"].split()[0] for p in cat.rows]) == gen.choice(["Dawn","Forest","Coastal","Midnight"])
    trend = np.array([.5 if t is None else t for t in cat.trend])
    cost = price/15000
    # Two mechanisms within each population, with an extra style interaction.
    if (seed//8)%2:
        u = .12+.29*taste+.24*passion+.27*(passion & (design | (cost<.45)))+.14*design
    else:
        u = .09+.31*taste+.46*passion+.12*design
    if kind == "weak":
        u = .55*taste+.2+.1*passion
    if kind == "dislike":
        u[np.isin(primary,roots[2:7])] *= .12
    if kind == "price":
        u -= .38*cost**2
    if kind == "trend":
        u = .45*u+.55*trend
    owned = gen.random(n)<(.36 if kind=="owned" else .035)
    u[owned] = 0
    s = ShoppingSession()
    s.request.constraints.maximum = int(gen.choice([9000,12000,15000]))
    s.request.recipient.owned = [cat.rows[i]["id"] for i in np.flatnonzero(owned)[::2]]
    cue = roots[0] if gen.random()<quality else roots[-1]
    if quality > 0:
        s.request.recipient.preferences = [RecipientPreference(topic=KEYWORDS[cue],polarity='positive')]
    profile = Profile(likes=[roots[1]] if seed%3==0 else [])
    return s, profile, np.clip(u,0,1), owned, cost, primary, gen.normal(size=n), kind


def run(seed: int, opts: dict) -> dict:
    args = opts.copy()
    cat = catalog(args.pop("catalog","full"))
    noise = args.pop("noise",.14)
    reasons = args.pop("reasons",True)
    quality = args.pop("quality",.7)
    cfg = Settings(seed=seed, **args)
    s, profile, u, owned, cost, roots, shocks, kind = world(seed,cat,quality)
    engine = Engine(cat,s,cfg,profile)
    valid = engine.valid
    # Independent constraint audit for the simulated population.
    audited = np.array([0 < p["simulated_price_minor"] <= s.request.constraints.maximum
                        and p["id"] not in s.request.recipient.owned and p["inventory_simulated"] > 0
                        and p["synthetic"] for p in cat.rows])
    oracle = np.sort(u[valid])[::-1]
    discount = 1/np.log2(np.arange(2,7))
    ideal = (np.exp2(oracle[:5])-1)@discount
    assert len(oracle)>=5
    cumulative = positives = violations = elapsed = 0
    covered = set()
    results = {}
    for step in range(1,26):
        start = perf_counter()
        i = engine.choose()
        if i is None:
            raise ValueError(f"Pool exhausted at {step} for {seed}")
        elapsed += perf_counter()-start
        covered.add(roots[i])
        cumulative += oracle[0]-u[i]
        violations += int(not audited[i])
        value = u[i]+noise*shocks[i]
        reason = "owned" if owned[i] else "price" if kind=="price" and cost[i]>.45 else None
        action = "pass" if reason or value<.48 else "super_like" if value>=.78 else "like"
        positives += action!="pass"
        f = Feedback(product_id=cat.rows[i]["id"],action=action,reason=reason if reasons else None)
        start = perf_counter()
        engine.apply(i,reward(f,cfg))
        elapsed += perf_counter()-start
        if step not in BUDGETS:
            continue
        # Diagnostic full-pool re-ranking, distinct from next-card suppression.
        scores = engine.scores()
        ids = np.flatnonzero(valid)
        top = ids[np.argsort(-scores[ids],kind="stable")[:5]]
        violations += int(np.sum(~audited[top]))
        metrics = [u[top].mean(),np.mean(u[top]>=.6),((np.exp2(u[top])-1)@discount)/max(ideal,1e-10),
                   cumulative,oracle[0]-u[top[0]],np.mean(np.abs(np.clip(scores[ids],0,1)-u[ids])),
                   positives/step,len(covered)/len(ROOTS),
                   sum(roots[a]!=roots[b] for j,a in enumerate(top) for b in top[j+1:])/10,
                   violations/(step+5*sum(k<=step for k in BUDGETS)),1000*elapsed/step]
        results[step] = list(map(float,metrics))
    return results


def configs():
    result = {f"{m}-{p}":dict(learner=m,policy=p) for m in ("fixed","beta","logistic")
              for p in ("random","greedy","epsilon","ucb","thompson")}
    for mode in ("random","popularity","content","hybrid"):
        result["cold-"+mode] = dict(learner="none",ranking=mode,policy="greedy")
    for code in ("one","multi","text"):
        result["repr-"+code] = dict(encoding=code)
    result.update({
        "no-conversation":{"quality":0}, "accurate":{"quality":1}, "poor":{"quality":.25},
        "slow":{"learner":"logistic","rate":.15}, "fast":{"learner":"logistic","rate":2},
        "weak-prior":{"prior":.2}, "strong-prior":{"prior":5},
        "explore-more":{"epsilon":.45}, "no-noise":{"noise":0}, "high-noise":{"noise":.32},
        "binary":{"learner":"logistic","super_reward":1,"positive":1,"negative":1},
        "equal-like":{"super_reward":.7}, "no-trend":{"trend":0}, "high-trend":{"trend":.15},
        "small":{"catalog":"small"}, "skew":{"catalog":"skew"}, "no-reasons":{"reasons":False},
        "no-learning":{"learner":"none"}, "no-semantic":{"semantic":0},
    })
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev",action="store_true")
    parser.add_argument("--n",type=int,default=96)
    options = parser.parse_args()
    start = 0 if options.dev else 8000
    runs = defaultdict(list)
    for name, cfg in configs().items():
        for seed in range(start,start+options.n):
            runs[name].append(run(seed,cfg))
        print(name,flush=True)
    out = OUT/("dev.json" if options.dev else "benchmark.json")
    out.write_text(json.dumps(dict(start=start,n=options.n,metrics=METRICS,runs=runs)),encoding="utf8")


if __name__ == "__main__":
    main()
