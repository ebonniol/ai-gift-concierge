"""Synthetic repeated visits. The policy can see only earlier observations."""
import argparse
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

import numpy as np

from backend.conversation import ShoppingSession, RecipientPreference
from backend.recommend import demo_catalog, Feedback
from backend.shortlist import Config, Optimization, optimize
from backend.longitudinal import MemoryPolicy, personalize
from scripts.benchmark import ROOTS, KEYWORDS

GROUPS = ("stable","gradual","abrupt","incorrect","contradictory","ownership","occasion","missing")
CASES = {
    "none":{"mode":"none"}, "confirmed":{"mode":"confirmed"}, "equal":{"mode":"equal"},
    "weighted":{"mode":"weighted"}, "decay":{}, "light":{"weight":.07}, "heavy":{"weight":.38},
    "short":{"half_life":45}, "long":{"half_life":720}, "unreliable":{"reliability":.5},
    "verified":{"reliability":1}, "conflict":{"conflict":.55}, "fast_drift":{"drift":1.8},
    "weak_cue":{"quality":.25}, "accurate_cue":{"quality":1}, "global":{"context":False},
    "correction":{"correct":True}, "last_only":{"limit":1}, "gifts_only":{"weight":0},
}
FIELDS = ("initial","final","swipes","repeat","violation","alignment","initial_repeat")
OPTIONS = Optimization(method="mmr")


def simulate(seed,mode="decay",weight=.18,half_life=180,reliability=.85,conflict=.12,
             drift=1.,quality=.6,context=True,correct=False,limit=6,visits=6):
    cat=demo_catalog()
    roots=np.array([p["interests"][0] for p in cat.rows])
    n=len(roots)
    prices=np.array([p["simulated_price_minor"] for p in cat.rows])
    rng=np.random.default_rng(seed)
    a,b,c,wrong=rng.permutation(ROOTS)[:4]
    group=GROUPS[seed%len(GROUPS)]
    taste=rng.random(n)
    policy=MemoryPolicy(mode=mode,weight=weight,half_life=half_life)
    history=[]
    gifts=[]
    trace=[]
    for j in range(visits):
        instant=datetime(2024,1,1,tzinfo=timezone.utc)+timedelta(days=160*j)
        occasion=("birthday","christmas")[j%2]
        shift=min(1.,j*drift/5) if group=="gradual" else float(group=="abrupt" and j>=3)
        fav=b if shift>=.5 else a
        if group=="occasion":
            fav=c if j%2 else a
            affinity=(roots==fav).astype(float)
        else:
            affinity=(roots==a)*(1-shift)+(roots==b)*shift
        # No learned weights enter this utility function.
        u=.08+.31*taste+.52*affinity+.08*((prices<5000)&(affinity>.5))
        owned={g["product_id"] for g in gifts}
        repeat=np.array([p["id"] in owned for p in cat.rows])
        u[repeat]=0
        # Common random draws even when a policy follows another trajectory.
        gen=np.random.default_rng(seed*101+j)
        show,cue_ok,confirm_ok,flip=gen.random(4)
        errors=gen.normal(0,.13,n)
        cap=int(gen.choice([7000,10000,13000]))
        s=ShoppingSession(today=instant.date())
        s.request.occasion.kind=occasion
        s.request.constraints.maximum=cap
        if show<.55:
            topic=wrong if (group=="incorrect" and j<2) or cue_ok>quality else fav
            s.request.recipient.preferences=[RecipientPreference(topic=KEYWORDS[topic],confidence=.55,
                                                                polarity="positive",origin="inferred")]
        cfg=Config(learner="fixed",policy="ucb",seed=seed*101+j)
        past=[row for row in history if row["visit"]>=j-limit or row["status"]=="confirmed"]
        if group=="missing":
            past=[]
        e=personalize(cat,s,cfg,past,gifts if mode!="none" and group!="missing" else [],policy,instant)
        def shortlist():
            return optimize(cat,e.pool,e.scores(),e.votes,OPTIONS)[0]
        cold=shortlist()
        shown=[]
        while not e.status()["recommended"]:
            idx=e.choose()
            if idx is None:
                break
            shown.append(idx)
            v=u[idx]+errors[idx]
            act="pass" if repeat[idx] or v<.46 else "super_like" if v>.8 else "like"
            e.record(Feedback(product_id=cat.rows[idx]["id"],action=act,reason="owned" if repeat[idx] else None),"fictional")
        final=shortlist()
        violations=[prices[i]>cap or (mode!="none" and group!="missing" and repeat[i]) for i in cold+shown+final]
        trace.append([float(u[cold].mean()),float(u[final].mean()),e.step,float(repeat[final].mean()),
                      float(np.mean(violations)),float(np.mean(roots[cold]==fav)),float(repeat[cold].mean())])
        # Write only after evaluation. Confirmations are external simulated observations.
        def observe(topic,source,confidence,status="pending"):
            history.append(dict(topic=str(topic),polarity=1,confidence=confidence,status=status,strength=1.,
                               last_seen=instant.isoformat(),source=source,visit=j,
                               occasion=occasion if source=="selection" and context else None))
        if j==0 or (correct and j==3):
            history=[x for x in history if x["status"]!="confirmed"]
            observe(fav if correct and j==3 or (confirm_ok<reliability and group!="incorrect") else wrong,
                    "shopper",1.,"confirmed")
        else:
            false=flip<(max(conflict,.65) if group=="contradictory" else conflict)
            observe(wrong if false else fav,"conversation",.45 if false else .8)
        chosen=max(final,key=lambda i:u[i]+errors[i])
        observe(roots[chosen],"selection",.75)
        gifts.append({"product_id":cat.rows[chosen]["id"],"status":"given"})
        if group=="ownership":
            gifts.extend({"product_id":cat.rows[i]["id"],"status":"given"} for i in final if i!=chosen)
    return trace


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--dev",action="store_true")
    dev=parser.parse_args().dev
    start,n=(21000,8) if dev else (24000,64)
    data={}
    for name,kwargs in CASES.items():
        data[name]=[simulate(i,**kwargs) for i in range(start,start+n)]
        print(name, np.mean(np.array(data[name])[:,1:],axis=(0,1)).round(4),flush=True)
    dest="phase5_dev" if dev else "phase5"
    Path(f"outputs/tables/{dest}.json").write_text(json.dumps(data,allow_nan=False),encoding="utf8")


if __name__=="__main__":
    main()
