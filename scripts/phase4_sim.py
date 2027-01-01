"""Paired Phase 4 experiments. Stopping sees only observable trajectory summaries."""
import argparse
from collections import defaultdict
from pathlib import Path
import json
from time import perf_counter

import numpy as np

from backend.conversation import RecipientPreference
from backend.recommend import Feedback, demo_catalog, feasible
from backend.shortlist import Config, Controls, Discovery, Optimization, optimize, similarities, stop_reason
from scripts.benchmark import world, KEYWORDS, TYPES

OUT = Path("outputs/tables")
MODES = ("accurate","incomplete","misleading","absent")
ARMS = {"ucb":("fixed","ucb"),"greedy":("fixed","greedy"),"epsilon":("fixed","epsilon"),
        "beta":("beta","epsilon"),"static":("none","greedy")}
STOPS = {**{f"fixed{k}":dict(stop="fixed",maximum=k) for k in (5,10,15,25)},
         **{name:dict(stop=name) for name in ("ranking","preference","confidence","hybrid")},
         "early":dict(minimum=3),"late":dict(minimum=9),"cap10":dict(maximum=10),
         "cap25":dict(maximum=25),"window1":dict(window=1),"window4":dict(window=4),
         "tight":dict(change=.12),"loose":dict(change=.60),"certain":dict(uncertainty=.25),
         "uncertain":dict(uncertainty=.75),"positive1":dict(positives=1),"positive4":dict(positives=4)}
OPTS = {"top":dict(method="top"),"mmr":dict(method="mmr"),"joint":{},
        "category":dict(similarity="category"),"lexical":dict(similarity="lexical"),
        "d0":dict(diversity=0),"d22":dict(diversity=.22),"d40":dict(diversity=.40),
        "d60":dict(diversity=.60),"bonus08":dict(bonus=.08),"bonus30":dict(bonus=.30),
        "pool6":dict(pool=6),"pool30":dict(pool=30)}
VARIATIONS = {"existing":dict(initialization="existing"),"confidence-init":dict(initialization="confidence"),
              "confirmed":dict(initialization="confirmed"),"decay":{}, "half":dict(influence=.5),
              "exploit":dict(optimism=.08),"explore":dict(optimism=.65),
              "noisy":dict(noise=.32),"quiet":dict(noise=.04)}
STRESS = ["clear","contradictory","rejection","super","restrictive","two","empty","exhaustion"]


def trajectory(seed, arm="ucb", stress="", noise=.14, optimism=.3, **changes):
    cat = demo_catalog()
    # Two hidden mechanisms for each group and cue condition across blocks.
    mode = MODES[(seed//16 + seed%4)%4]
    if stress=="clear":
        mode = "accurate"
    s, profile, utility, owned, cost, roots, shocks, kind = world(seed,cat,1.)
    cue = s.request.recipient.preferences[0]
    if mode=="absent":
        s.request.recipient.preferences = []
    elif mode=="misleading":
        false = min(KEYWORDS,key=lambda k:utility[roots==k].mean())
        s.request.recipient.preferences = [RecipientPreference(topic=KEYWORDS[false],polarity="positive",confidence=.55)]
    elif mode=="incomplete":
        cue.confidence = .45
    elif stress=="clear":
        noise = .02
    if stress=="restrictive":
        s.request.constraints.maximum = 1200
    if stress in ("two","empty","exhaustion"):
        count = {"two":2,"empty":0,"exhaustion":4}[stress]
        s.request.constraints.maximum = 20000
        s.request.recipient.owned = [p["id"] for p in cat.rows[count:]]
    learner, policy = ARMS[arm]
    if arm=="static":
        changes["initialization"]="existing"
    cfg = Config(learner=learner,policy=policy,seed=seed,optimism=optimism,controls=Controls(**changes))
    e = Discovery(cat,s,cfg,profile)
    states = []
    while True:
        states.append((e.pool.copy(),e.scores(),e.votes.copy()))
        if e.step>=25 or e.history[-1]["families"]<3 or (i:=e.choose()) is None:
            break
        reason = "owned" if owned[i] else "price" if kind=="price" and cost[i]>.45 else None
        value = utility[i]+noise*shocks[i]
        if stress=="contradictory" and e.step%2:
            value = 1-value
        if stress=="super" and e.step<4:
            value = 1
        if stress=="rejection":
            value = -1
        action = "pass" if reason or value<.48 else "super_like" if value>=.78 else "like"
        e.record(Feedback(product_id=cat.rows[i]["id"],action=action,reason=reason),"simulation")
    return e,states,utility,mode,kind


def audit(seed,arm="ucb",stress="",**changes):
    e,states,u,mode,kind = trajectory(seed,arm,stress,**changes)
    cat = e.cat
    sim = similarities(cat)["mixed"]
    oracle = np.sort(u[e.valid])[::-1]
    results = {}

    def evaluate(step, code):
        if (step,code) in results:
            return results[step,code]
        mask,scores,votes = states[step]
        opt = Optimization(**OPTS[code])
        start = perf_counter()
        ids,*_ = optimize(cat,mask,scores,votes,opt)
        elapsed = (perf_counter()-start)*1000
        vals = u[ids]
        discount = 1/np.log2(np.arange(2,2+min(len(oracle),3)))
        ideal = (np.exp2(oracle[:3])-1)@discount
        pairs = [sim[a,b] for j,a in enumerate(ids) for b in ids[j+1:]]
        families = [cat.families[i] for i in ids]
        violations = sum(bool(feasible(cat.rows[i],e.session,e.profile)) or not mask[i] or votes[i]<0 for i in ids)
        best = float(max(vals,default=0))
        liked = int(sum(votes>0))
        row = dict(step=step,kind=kind,mode=mode,count=len(ids),utility=float(vals.mean()) if ids else 0.,
                   best=best,precision=float(sum(vals>=.6)/3),
                   ndcg=float(((np.exp2(vals)-1)@discount[:len(ids)])/ideal) if ideal else 0.,
                   regret=float(oracle[0]-best) if len(oracle) else None,
                   hit=int(best==oracle[0] and bool(ids)) if len(oracle) else None,
                   similarity=float(np.mean(pairs)) if pairs else None,
                   diversity=float(1-np.mean(pairs)) if pairs else None,
                   redundancy=float(np.mean(np.array(pairs)>.65)) if pairs else None,
                   categories=len({cat.rows[i]["interests"][0] for i in ids}),
                   unique=int(len(set(families))==len(ids)),
                   retention=float(sum(votes[ids]>0)/liked) if liked else None,
                   violations=int(violations),empty=int(not ids),incomplete=int(len(ids)<3),
                   excessive=int(step>15),ms=elapsed,ids=ids)
        results[step,code] = row
        return row

    def stop(c):
        for i in range(len(states)):
            reason = stop_reason(e.history[:i+1],c)
            if reason:
                return i,reason
        raise RuntimeError("No terminal state")

    def outcome(i,why,code):
        rec = evaluate(i,code)
        later = evaluate(len(states)-1,code)
        return dict(rec,reason=why,premature=int(i<len(states)-1 and later["utility"]-rec["utility"]>.1))

    main = stop(Controls())
    yield "run",outcome(*main,"joint")
    if not stress:
        yield "cold",outcome(0,"diagnostic","joint")
    if stress or (changes and arm!="static"):
        return
    for label,params in STOPS.items():
        if arm!="ucb" and label not in ("fixed5","fixed10","fixed15","fixed25","hybrid"):
            continue
        point = stop(Controls(**params))
        for code in (("top","mmr","joint") if label in ("fixed5","fixed10","fixed15","fixed25","hybrid") else ("joint",)):
            yield label+"-"+code,outcome(*point,code)
    if arm=="ucb":
        for code in OPTS:
            yield "opt-"+code,outcome(*main,code)
        # Simulated manual decision is illustrative, never used by runtime.
        manual = next((i for i,m in enumerate(e.history) if m["positive"]>=2 or i>=8),len(states)-1)
        yield "manual",outcome(manual,"manual_request","joint")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev",action="store_true")
    args = parser.parse_args()
    start,n = (12000,16) if args.dev else (16000,128)
    runs = defaultdict(list)
    for seed in range(start,start+n):
        for arm in ARMS:
            for key,row in audit(seed,arm):
                runs[arm+"-"+key].append(row)
        for name,config in VARIATIONS.items():
            if config:
                comparison = audit(seed,**config)
                runs["init-"+name].append(next(comparison)[1])
                runs["cold-"+name].append(next(comparison)[1])
        if seed<start+16:
            for case in STRESS:
                runs["stress-"+case].append(next(audit(seed,stress=case))[1])
        if seed%16==0:
            print("seed",seed,flush=True)
    path = OUT/("phase4_dev.json" if args.dev else "phase4.json")
    path.write_text(json.dumps(dict(start=start,n=n,runs=runs),allow_nan=False),encoding="utf8")
    for key in ("ucb-fixed5-joint","ucb-fixed15-joint","ucb-hybrid-joint","ucb-hybrid-top","ucb-hybrid-mmr"):
        print(key, [round(np.mean([r[m] for r in runs[key]]),4) for m in ("utility","step","diversity")])


if __name__=="__main__":
    main()
