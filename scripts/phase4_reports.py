"""Render Phase 4 results from synthetic session traces only."""
from collections import Counter
from html import escape
import json
from pathlib import Path
import numpy as np

from scripts.phase4_sim import ARMS, STOPS, OPTS, STRESS, MODES, TYPES, OUT
from backend.recommend import demo_catalog

BASE="ucb-hybrid-joint"
FIXED=[f"ucb-fixed{k}-joint" for k in (5,10,15,25)]
RULES=FIXED+[f"ucb-{name}-joint" for name in ("ranking","preference","confidence","hybrid")]+["ucb-manual"]


def save(path,text):
    Path(path).write_text(text.strip()+"\n",encoding="utf8",newline="\n")


def metric(k,m,field=None,val=None):
    return np.array([x[m] for x in runs[k] if x[m] is not None and (field is None or x[field]==val)])


def mean(k,m):
    a=metric(k,m)
    return float(a.mean()) if len(a) else float("nan")


def interval(a):
    return f"{a.mean():.4f} +/- {1.96*a.std(ddof=1)/np.sqrt(len(a)):.4f}"


def table(headers,rows):
    return "\n".join(["| "+" | ".join(headers)+" |","|"+"---|"*len(headers)]+
                     ["| "+" | ".join(map(str,row))+" |" for row in rows])


def report(keys,metrics):
    return table(["Run",*metrics],[[k,*[f"{mean(k,m):.4f}" if len(metric(k,m)) else "-" for m in metrics]] for k in keys])


def frontier(keys):
    def coords(k):
        return np.array([-mean(k,"step"),mean(k,"utility"),mean(k,"diversity")])
    return [k for k in keys if not any(np.all(coords(j)>=coords(k)) and np.any(coords(j)>coords(k)) for j in keys)]


def paired(keys):
    return table(["Alternative","Utility delta","Swipes delta","Diversity delta"],[
        [k,*[interval(metric(k,m)-metric(BASE,m)) for m in ("utility","step","diversity")]] for k in keys])


def main():
    global runs
    data=json.loads((OUT/"phase4.json").read_text(encoding="utf8"))
    runs=data["runs"]
    assert data["n"]==128
    core=[f"{a}-{s}-{m}" for a in ARMS for s in ("fixed5","fixed10","fixed15","fixed25","hybrid")
          for m in ("top","mmr","joint")]
    methods=["ucb-hybrid-"+m for m in ("top","mmr","joint")]
    extra=["ucb-"+name+"-joint" for name in list(STOPS)[8:]]
    opts=["ucb-opt-"+name for name in OPTS]
    stress=["stress-"+x for x in STRESS]
    variants=[k for k in runs if k.startswith("init-")]
    costs=[0,.001,.003,.005,.01,.02]
    efficient=frontier(RULES)
    lines=["# Phase 4 benchmark", """128 paired synthetic trajectories per main configuration. All intervals are approximate 95% half-widths. Use the [stopping protocol](phase4_stopping_methodology.md) and [optimizer specification](phase4_optimization_methodology.md) for definitions. No human stopping choices were collected.""",
           "## Effort versus quality", "![Frontier](../figures/phase4_frontier.svg)",
           report(RULES,["utility","best","precision","ndcg","regret","hit","step","diversity"]),
           table(["Policy","Mean utility","SD","Swipe p10 / median / p90","Excessive","Premature","Reasons"],[
               [k,interval(metric(k,"utility")),f'{metric(k,"utility").std(ddof=1):.3f}',
                " / ".join(f"{x:g}" for x in np.percentile(metric(k,"step"),[10,50,90])),
                f'{mean(k,"excessive"):.3f}',f'{mean(k,"premature"):.3f}',
                ", ".join(f"{a} {b}" for a,b in Counter(x["reason"] for x in runs[k]).items())] for k in RULES]),
           "![Swipe counts](../figures/phase4_distribution.svg)",
           "## Paired changes relative to fixed updates, diagonal UCB, hybrid stopping and joint optimization",
           "Positive utility or diversity favors the row. Negative swipe counts mean less work.",
           paired([k for k in RULES+methods[:2] if k!=BASE]),
           "## Shortlist methods at a common stop",report(methods,["utility","best","similarity","categories","unique","redundancy","retention","ms"]),
           "![Examples](../figures/phase4_examples.svg)",
           "## Effort assumptions",
           "Nondominated among the nine stopping policies for fewer interactions, higher mean utility and higher diversity: "+", ".join(efficient)+". Exact ties are retained. This uses sample means and does not establish statistical dominance.",
           table(["Run",*[str(c) for c in costs]],[[k,*[f'{mean(k,"utility")-c*mean(k,"step"):.4f}' for c in costs]] for k in RULES]),
           "Net value subtracts an assumed cost per swipe from mean shortlist utility. These are illustrative costs, not measured shopper values. The manual proxy stops on two positive actions or eight interactions. Real manual requests and accepted suggestions are stored separately in the session.",
           "## Joint comparisons across all five Phase 3 arms",
           "![Quality](../figures/phase4_quality.svg)",
           report(core,["step","utility","best","precision","ndcg","regret","hit","diversity","retention","ms"]),
           "## Constraint audit and stress tests",
           f"Across the 75 main cells, {sum(sum(metric(k,'violations')) for k in core):.0f} invalid items among {sum(sum(metric(k,'count')) for k in core):.0f} returned slots. Cells share trajectories. Main incomplete rate {np.mean([mean(k,'incomplete') for k in core]):.3%}.",
           report(stress,["step","count","utility","best","diversity","empty","incomplete","unique","violations"]),
           "Each stress case uses 16 trajectories. A dash marks undefined values. Empty results score zero utility. An incomplete set is expected when constraints bind.",
           "## Interpretation",
           "Hybrid stopped after 10.09 swipes on average, saving 4.91 against fixed 15 at a cost of 0.0182 mean utility. Against fixed 10, the mean gain of 0.0097 has an interval spanning zero and no effort advantage. Confidence alone always hit the cap in the UCB reference. Ranking stability was fast but more often premature. Longer exploration raised mean quality here. Cost and diversity determine which trade-off is appropriate."]
    save("outputs/reports/phase4_benchmark_report.md","\n\n".join(lines))
    init=["init-existing","init-confidence-init","init-confirmed",BASE]
    cold=["cold-existing","cold-confidence-init","cold-confirmed","ucb-cold"]
    sens=["# Phase 4 sensitivity", "All changes are comparisons against the frozen hybrid UCB reference. These runs share seed-level worlds and feedback shocks where applicable. Values are synthetic.",
          "## Cold and final mean utility by description quality",
          table(["Initialization",*MODES],[[k,*[f'{metric(k,"utility","mode",m).mean():.4f}' for m in MODES]] for k in cold+init]),
          "Confidence and decay are identical before the first observation. An absent cue leaves any confirmed profile in place. Misleading cues target the least useful simulated category. This is a stress test, not an estimate of real extraction errors.",
          "## Thresholds, exploration, noise and optimizer sensitivity",
          report([BASE]+extra+variants+opts,["step","utility","best","diversity","redundancy","premature","ms"]),
          "![Diversity](../figures/phase4_diversity.svg)",paired(extra+variants+opts),
          "## Recipient slices",
          table(["Policy",*TYPES],[[k,*[f'{metric(k,"utility","kind",g).mean():.3f}' for g in TYPES]]
              for k in [a+"-run" for a in ARMS]+methods[:2]+FIXED]),
          "Each main slice contains 16 seeds. These comparisons are descriptive. High diversity weights can trade away relevance, while a smaller pool can restrict alternatives. Inspect the group rows alongside the overall means. See [handoff](phase4_handoff.md) for provisional choices."]
    save("outputs/reports/phase4_sensitivity_report.md","\n\n".join(sens))
    metrics="step count utility best precision ndcg regret hit similarity diversity redundancy categories unique retention violations empty incomplete excessive premature ms".split()
    save("portfolio/evaluation/phase4_metrics.md","# Simulated Phase 4 means\n\n"+report(list(runs),metrics)+"\n\n"+
         table(["Run","Swipe counts","Stop reasons"],[[k,str(dict(sorted(Counter(metric(k,"step")).items()))).replace("np.int64(","").replace(")",""),
          str(dict(Counter(x["reason"] for x in v)))] for k,v in runs.items()]))
    figures(efficient,opts)


def label(x,y,value,size=15,color="#193449"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(str(value))}</text>'


def svg(name,title,subtitle,body,height=500):
    doc = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}"><title>{escape(title)}</title><rect width="960" height="{height}" fill="#f5f8fa"/><g font-family="Arial,sans-serif">'+label(35,43,title,26)+label(35,73,subtitle)+body+'</g></svg>'
    for folder in ["portfolio/diagrams","outputs/figures"]:
        save(folder+"/phase4_"+name+".svg",doc)


def figures(efficient,opts):
    for key,title,steps in [
        ("stopping","When should the next swipe be optional?",[
            "Rebuild the pool from feasible unseen and positive items. Exclude passes.",
            "Report shortages or exhaustion first. Suggest review at the interaction cap.",
            "Check minimum effort, positive actions and weighted evidence.",
            "Require stable ranks plus stable weights or adequate confidence.",
            "Offer review. The shopper may finish early, continue or change the request."]),
        ("optimization","Joint choice of three independent alternatives",[
            "Gate by stock, delivery, individual budget, ownership, exclusions and safety.",
            "Normalize exploitation scores and reward recorded positive actions.",
            "Reserve representatives of three families, then positives and high scores.",
            "Enumerate triples with distinct families. Reward quality and pair distance.",
            "Select the best bounded triple. Show actual count if fewer than three exist."])]:
        body=""
        for i,text in enumerate(steps):
            y=102+i*76
            body+=f'<rect x="35" y="{y}" width="885" height="59" rx="8" fill="#dcefe9"/>'+label(54,y+35,str(i+1),20)+label(95,y+35,text,17)
        svg(key,title,"Phase 4 / provisional decision process",body)
    freq=Counter(int(x) for x in metric(BASE,"step"))
    body=""
    for i in range(1,16):
        h=freq[i]*260/max(freq.values())
        x=46+i*54
        body+=f'<rect x="{x}" y="{388-h}" width="33" height="{h}" fill="#15786f"/>'+label(x,380-h,freq[i])+label(x,415,i)
    svg("distribution","Hybrid stopping times","Synthetic UCB sessions / counts above bars, swipe number below",body+label(35,465,"128 paired worlds / minimum 5, cap 15"))
    for name,keys,title,xfield in [
        ("quality",FIXED,"Mean shortlist utility over interactions","step"),
        ("frontier",RULES,"Effort, utility and diversity","step"),
        ("diversity",["ucb-opt-"+k for k in ("d0","joint","d22","d40","d60")],"Relevance versus diversity","diversity")]:
        body=""
        points=[]
        xmin,xmax=(0,26) if xfield=="step" else (.4,.86)
        for j in range(6):
            x=85+95*j
            y=410-j*55
            body+=f'<path d="M85 {y}H570" stroke="#c4d2dc"/>'+label(32,y+5,f"{.56+j*.045:.3f}",13)
            body+=label(x-6,435,f"{xmin+j*(xmax-xmin)/5:.2f}",13)
        for j,k in enumerate(keys):
            x=85+475*(mean(k,xfield)-xmin)/(xmax-xmin)
            y=410-275*(mean(k,"utility")-.56)/.225
            points.append(f"{x},{y}")
            color="#087369" if k in efficient or name!="frontier" else "#97431a"
            if name=="frontier":
                shift=[(6,18),(5,18),(-15,-8),(6,-6),(-20,-8),(-12,-14),(7,-6),(8,-5),(-10,-10)][j]
            else:
                shift=(7,-6)
            body+=f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>'+label(x+shift[0],y+shift[1],j+1,13)
            body+=label(597,118+j*34,f"{j+1}  {k.replace('ucb-','')}   D {mean(k,'diversity'):.3f}",14,color)
        if name!="frontier":
            body+='<polyline points="'+" ".join(points)+'" fill="none" stroke="#087369" stroke-width="2"/>'
        body+=label(85,471,"Mean swipes" if xfield=="step" else "Mean pairwise diversity")
        svg(name,title,"Synthetic mean utility on vertical axis / D = diversity. Teal marks nondominated policies in the effort chart." if name=="frontier" else "Synthetic worlds / vertical axis = mean shortlist utility, D = mean pairwise diversity",body)
    body=""
    for j,k in enumerate(RULES):
        y=114+j*39
        body+=label(35,y,k.replace("ucb-",""))+f'<rect x="230" y="{y-14}" width="{mean(k,"step")*20}" height="17" fill="#19776e"/>'+label(747,y,f'{mean(k,"step"):.1f} / {mean(k,"utility"):.3f}')
    svg("fixed","Fixed and adaptive stopping","Synthetic comparison / bar length = mean swipes. Right column shows swipes and utility.",body)
    pair=max(zip(runs["ucb-hybrid-top"],runs[BASE]),key=lambda x:x[1]["diversity"]-x[0]["diversity"])
    body=""
    for j,row in enumerate(pair):
        x=38+455*j
        body+=label(x,132,"Top three" if not j else "Joint optimization",21)
        for i,idx in enumerate(row["ids"]):
            body+=label(x,192+52*i,demo_catalog().rows[idx]["title"],18)
        body+=label(x,372,f'Diversity {row["diversity"]:.3f} / utility {row["utility"]:.3f}',17,"#087369")
    svg("examples","How the optimizer changes one shortlist","Fictional products / largest observed diversity increase in the paired sample, not a typical result",body,420)


if __name__=="__main__":
    main()
