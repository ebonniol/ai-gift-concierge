"""Create synthetic aggregate reports and editable paired SVG figures."""
import json
from pathlib import Path
from html import escape
import numpy as np

from scripts.benchmark import BUDGETS, METRICS, configs

data = json.loads(Path("outputs/tables/benchmark.json").read_text("utf8"))
runs = data["runs"]
n = data["n"]
assert n >= 32 and list(runs) == list(configs())
out = Path("outputs/reports")


def save(path, text):
    Path(path).write_text(text.strip()+"\n", encoding="utf8", newline="\n")


def values(name, k=25, m="utility"):
    return np.array([row[str(k)][METRICS.index(m)] for row in runs[name]])


def summary(a):
    sd = a.std(ddof=1)
    return f"{a.mean():.4f} +/- {1.96*sd/np.sqrt(len(a)):.4f}"


def table(names, metrics, k=25):
    lines = ["| Run | "+" | ".join(metrics)+" |", "|---|"+"---:|"*len(metrics)]
    for name in names:
        lines.append("| "+name+" | "+" | ".join(f"{values(name,k,m).mean():.4f}" for m in metrics)+" |")
    return "\n".join(lines)


def svg(name,title,subtitle,body,height):
    text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}"><title>{escape(title)}</title><rect width="960" height="{height}" fill="#f5f7f9"/><g font-family="Arial,sans-serif" font-size="16" fill="#163145"><text x="38" y="46" font-size="26" font-weight="bold">{escape(title)}</text><text x="38" y="78">{escape(subtitle)}</text>'+body+'</g></svg>'
    for folder in ("outputs/figures","portfolio/diagrams"):
        save(Path(folder,"phase3_"+name+".svg"),text)


def curves(metric,title,limit):
    body = ""
    for i in range(5):
        y = 410-i*70
        body += f'<path d="M90 {y}H860" stroke="#c7d3d9"/><text x="30" y="{y+5}">{limit*i/4:.2f}</text>'
    for k in BUDGETS:
        body += f'<text x="{36*k-8}" y="438">{k}</text>'
    for j,(name,color) in enumerate(zip(["cold-hybrid","fixed-ucb","beta-epsilon","logistic-thompson"],["#834d9c","#006e62","#b54620","#30599d"])):
        pts = [(36*k,410-280*values(name,k,metric).mean()/limit) for k in BUDGETS]
        coords = " ".join(f"{x},{y:.2f}" for x,y in pts)
        body += f'<polyline points="{coords}" stroke="{color}" stroke-width="3" fill="none"/>'
        for x,y in pts:
            body += f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>'
        body += f'<text x="{40+222*j}" y="485" font-weight="bold" fill="{color}">{name}</text>'
    svg(metric,title,f"Synthetic means across {n} seeds per configuration / horizontal axis = swipes",body,515)


def differences(names,key,title):
    body = ""
    for j,name in enumerate(names):
        ref = reference(name)
        d = values(name)-values(ref)
        y = 125+32*j
        x = 545+d.mean()*1700
        spread = 1.96*d.std(ddof=1)/np.sqrt(n)*1700
        body += f'<text x="38" y="{y+5}">{name}</text><path d="M545 {y-16}v32" stroke="#a3b0ba"/><path d="M{x-spread} {y}h{2*spread}" stroke="#315e7f" stroke-width="3"/><circle cx="{x}" cy="{y}" r="5" fill="#008170"/><text x="838" y="{y+5}">{d.mean():+.4f}</text>'
    svg(key,title,"Synthetic change in utility@5 at 25 swipes / paired 95% intervals / see report for controls",body,145+32*len(names))


def reference(name):
    return "logistic-epsilon" if name in ("binary","slow","fast") else "beta-epsilon"


def main():
    core = list(runs)[:19]
    extra = list(runs)[19:]
    lines = ["# Phase 3 synthetic benchmark", "",
             f"{n} paired seeds per configuration. Utility is the mean hidden utility of the five highest diagnostic scores. All results are simulated. See [design and metric definitions](phase3_simulation_report.md).", "",
             "![Utility](../figures/phase3_utility.svg)", "", "![Regret](../figures/phase3_cumulative.svg)", "",
             "## Utility by swipe budget", "", "Mean +/- approximate 95% interval half-width, with sample SD at 25.", "",
             "| Configuration | 5 | 10 | 15 | 25 | SD |", "|---|---:|---:|---:|---:|---:|"]
    for name in core:
        lines.append("| "+name+" | "+" | ".join(summary(values(name,k)) for k in BUDGETS)+f" | {values(name).std(ddof=1):.4f} |")
    lines += ["", "## Paired utility contrasts at 25", ""]
    for a,b in [("fixed-ucb","beta-epsilon"),("fixed-ucb","fixed-greedy"),("fixed-ucb","cold-hybrid"),("fixed-thompson","fixed-ucb")]:
        lines.append(f"- {a} minus {b} = {summary(values(a)-values(b))}")
    for k in BUDGETS:
        lines += ["", f"## {k} swipes", "", table(core,METRICS[:6],k), "", table(core,METRICS[6:],k)]
    lines += ["", "## Interpretation", "",
              "Fixed updates with contextual UCB are a useful next comparison against greedy and Bayesian policies. Random exposure reaches more categories but incurs greater cumulative cost. Top-five diversity can remain low even with broad exposure. Strong fixed updates improve ordering in this simulator but can increase absolute utility error. Small gaps between fixed policies should not determine a winner. No stopping threshold is inferred."]
    save(out/"phase3_benchmark_report.md","\n".join(lines))
    lines = ["# Phase 3 sensitivity and ablations", "", "Each row changes the indicated setting from beta-epsilon except learning-rate and binary experiments, which use logistic-epsilon. Same seed index within each pair. Differences for resized catalogs also include a changed candidate population. Delta is utility@5 minus control at 25 swipes with an approximate paired 95% interval half-width.", "",
             "![Sensitivity](../figures/phase3_sensitivity.svg)", "", "![Trend](../figures/phase3_trend.svg)", "",
             "| Run | Change | 5 | 10 | 15 | 25 | Delta |", "|---|---|---:|---:|---:|---:|---:|"]
    for name in extra:
        lines.append("| "+name+" | "+str(configs()[name])+" | "+" | ".join(f"{values(name,k).mean():.4f}" for k in BUDGETS)+" | "+summary(values(name)-values(reference(name)))+" |")
    lines += ["", "## Additional diagnostics at 25", "",table(extra,["precision","ndcg","cumulative","error","coverage","diversity","violation"]), "",
              "## Interpretation", "",
              "Accurate cues help and incorrect ones anchor the ranker. Removing the conversation can outperform a noisy cue after 25 swipes. A weaker prior adapts faster. The lexical comparison uses TF-IDF over title and taxonomy paths, while hybrid adds category expansion. One-root and multi-root comparisons coincide on this single-root demo. No claim about multi-label generalization follows. Trend effects depend on the synthetic population and cap. Reason availability shows no clear advantage here. Price and ownership still require distinct semantics. Catalog changes also remap fictional signals and draws, so size and skew comparisons are exploratory."]
    lines += ["", "## Synthetic trend checks", "",
              "scripts.trend_check recomputes the following on the unchanged demo. At the last window the viral projector score moves from 0.6901 to 0.7360 for a technology enthusiast and 0.2700 to 0.3159 for someone who hates technology. The same small boost preserves a large preference gap. Explicit exclusions are hard filters. The spike SKU on day index 5 rises from 0.3864 to 0.4323 for the enthusiast, then falls to 0.3451 at index 11. The stale SKU stays at 0.4308 with or without the term. The term is bounded but does not detect manipulation.", "",
              "## Utility at 25 by simulated group", "",
              "Twelve profiles each. Read as diagnostics only.", "",
              "| Group | Fixed UCB | Beta epsilon | No conversation | No trend |", "|---|---:|---:|---:|---:|"]
    from scripts.benchmark import TYPES
    for i, label in enumerate(TYPES):
        lines.append("| "+label+" | "+" | ".join(f"{values(name)[i::8].mean():.4f}" for name in ("fixed-ucb","beta-epsilon","no-conversation","no-trend"))+" |")
    save(out/"phase3_sensitivity_report.md","\n".join(lines))
    curves("utility","Mean top-five utility over successive swipes",.8)
    curves("cumulative","Cumulative regret against a repeating oracle",16)
    differences(extra,"sensitivity","Sensitivity and component removals")
    differences(["no-trend","beta-epsilon","high-trend"],"trend","Trend cap / zero, default 0.06 and high 0.15")
    stats = ["| Run | Swipes | Metric | Mean | SD | Lower 95% | Upper 95% |","|---|---:|---|---:|---:|---:|---:|"]
    for name in runs:
        for k in BUDGETS:
            for metric in METRICS:
                a = values(name,k,metric)
                m,sd = a.mean(),a.std(ddof=1)
                h = 1.96*sd/np.sqrt(n)
                stats.append(f"| {name} | {k} | {metric} | {m:.6f} | {sd:.6f} | {m-h:.6f} | {m+h:.6f} |")
    save("portfolio/evaluation/phase3_metrics.md","# Simulated metrics, descriptive intervals\n\n"+"\n".join(stats))
    for key,title,steps in [
        ("features","Product representation", [("1   Source fields","Identity, title, price and operational status with provenance"),("2   Encode","Root, tags, paths, gift attributes and explicit unknown indicators"),("3   Compare","Normalized TF-IDF and taxonomy-expanded request similarity"),("4   Rank","Feasibility gate followed by bounded weighted scoring")]),
        ("learning","Session preference update",[("1   Expose","Choose one feasible, unseen product family"),("2   Interpret","Pass, like or super-like and optional reason"),("3   Attribute","No taste penalty for price, ownership or duplicate passes"),("4   Update","Adjust session weights and re-rank. Confirmed profile is unchanged.")]),
        ("exploration","Exploitation and exploration",[("Greedy","Choose the highest current estimate"),("Random or epsilon","Trade immediate score for a random feasible observation"),("Diagonal UCB","Raise scores for contexts with limited evidence"),("Posterior sampling","Perturb the estimate using feature-level Beta uncertainty")]),
        ("bayes","Fractional Beta update",[("Prior","Each feature begins with Beta(a, a)"),("Allocate","Credit = absolute reward times feature share"),("Observe","Add credit to alpha for positives or beta for negatives"),("Estimate","Signed preference = (alpha - beta) / (alpha + beta)")])]:
        body = ""
        for i,(heading,desc) in enumerate(steps):
            y = 110+i*100
            body += f'<rect x="38" y="{y}" width="884" height="82" rx="10" fill="#dcefe9"/><text x="58" y="{y+31}" font-weight="bold">{heading}</text><text x="58" y="{y+59}">{desc}</text>'
        svg(key,title,"Phase 3 / synthetic development workflow",body,530)


if __name__ == "__main__":
    main()
