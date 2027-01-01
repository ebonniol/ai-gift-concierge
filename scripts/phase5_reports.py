"""Render anonymous aggregate metrics and diagrams from the two simulation splits."""
import json
from pathlib import Path
from html import escape

import numpy as np

from scripts.phase5_sim import CASES, GROUPS, FIELDS

NAMES=("none","gifts_only","confirmed","equal","weighted","decay")
COLORS=("#52637a","#14756c","#ba501b","#6748ac")


def write(path,text):
    file=Path(path)
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_text(text.strip()+"\n",encoding="utf8",newline="\n")


def read(suffix,n):
    data=json.loads(Path("outputs/tables/phase5"+suffix+".json").read_text(encoding="utf8"))
    result={name:np.array(data[name]) for name in CASES}
    assert all(a.shape==(n,6,len(FIELDS)) and np.isfinite(a).all() for a in result.values())
    assert all(np.array_equal(result["none"][:,0],a[:,0]) for a in result.values() if a is not result["accurate_cue"] and a is not result["weak_cue"])
    return result


def interval(v):
    m=v.mean()
    radius=1.96*v.std(ddof=1)/np.sqrt(len(v))
    return f"{m:+.3f} [{m-radius:+.3f}, {m+radius:+.3f}]"


def metrics(data,dev):
    a=["# Phase 5 | Repeated synthetic shopping","",
       "Each arm uses 64 held-out recipients and six visits. Return means cover visits 2–6. "
       "Utility is the mean latent value of the initial or final MMR list. Repeats are slot fractions. "
       "Violations count over-budget or known-owned exposures across initial lists, swipes and final lists as a fraction. "
       "Alignment is the share of initial slots matching the dominant interest.","",
       "Arm | Initial | Final | Swipes | Final repeat | Violations | Alignment | Initial repeat | Dev initial | Dev final",
       "---|"*9+"---"]
    for name,v in data.items():
        nums=[*v[:,1:].mean((0,1)),*dev[name][:,1:,:2].mean((0,1))]
        a.append(name+" | "+" | ".join(f"{x:.4f}" for x in nums))
    a+=["","## Paired differences","",
        "Approximate 95% intervals use the recipient-level paired mean difference ± 1.96 standard errors. "
        "Visits within a recipient are averaged before comparison. Exploratory comparisons have no multiplicity adjustment.","",
        "Arm minus reference | Initial | Final | Swipes | Final repeat","---|---|---|---|---"]
    for name,ref in [(n,"none") for n in NAMES[1:]]+[("weighted","gifts_only"),("weighted","decay"),("correction","decay")]:
        delta=(data[name]-data[ref])[:,1:].mean(1)
        a.append(name+" minus "+ref+" | "+" | ".join(interval(v) for v in delta.T[:4]))
    a+=["","## Visits","", "Visit | Arm | Initial | Final | Swipes | Alignment","---|---|---|---|---|---"]
    for j in range(6):
        for name in ("none","weighted","decay"):
            a.append(f"{j+1} | {name} | "+" | ".join(f"{x:.3f}" for x in data[name][:,j].mean(0)[[0,1,2,5]]))
    a+=["","## Drift and context","",
        "Eight recipients per group. Initial utility on return visits and after the fourth visit, when the correction becomes available.","",
        "Group | None | Weighted | Decay | Decay visits 5–6 | Corrected visits 5–6 | Weighted initial visits 1 through 6",
        "---|---|---|---|---|---|---"]
    for i,g in enumerate(GROUPS):
        vals=[data[k][i::8,j:,0].mean() for k,j in (("none",1),("weighted",1),("decay",1),("decay",4),("correction",4))]
        a.append(g+" | "+" | ".join(f"{x:.3f}" for x in vals)+" | "+", ".join(f"{x:.3f}" for x in data["weighted"][i::8,:,0].mean(0)))
    return "\n".join(a)


def label(x,y,value,size=17,color="#18334c"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(str(value))}</text>'


def figure(key,title,subtitle,rows=None,series=None):
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="450" viewBox="0 0 880 450" font-family="Arial,sans-serif">',
           '<rect width="880" height="450" fill="#f4f8fa"/>',label(40,38,"05   /   GIFT CONCIERGE     +     SYNTHETIC DEMO",14,COLORS[1]),
           label(40,81,title,29),label(40,111,subtitle,16)]
    if rows:
        for i,(left,right) in enumerate(rows):
            y=138+i*74
            parts.extend([f'<rect x="40" y="{y}" width="800" height="60" rx="8" fill="white"/>',
                          label(55,y+37,left,19,COLORS[1]),label(295,y+37,right,16)])
    else:
        for i in range(5):
            y=374-i*51
            parts+= [label(34,y+6,i/4,14),f'<path d="M85 {y}H805" stroke="#d4dfe5"/>']
        for j in range(6):
            parts.append(label(81+j*144,401,j+1))
        parts.append(label(416,433,"Visit",15))
        for i,(name,values) in enumerate(series):
            color=COLORS[i]
            parts.append(label(85+i*195,145,name,16,color))
            points=[(85+j*144,374-v*204) for j,v in enumerate(values)]
            path=" ".join(f"{x},{y:.2f}" for x,y in points)
            parts.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="3"/>')
            parts.extend(f'<circle cx="{x}" cy="{y:.2f}" r="4" fill="{color}"/>' for x,y in points)
    for dest in ("outputs/figures","portfolio/diagrams"):
        write(f"{dest}/phase5_{key}.svg","\n".join(parts+["</svg>"]))


def main():
    data=read("",64)
    table=metrics(data,read("_dev",8))
    write("portfolio/evaluation/phase5_metrics.md",table)
    write("outputs/reports/phase5_longitudinal_evaluation.md",table+"\n\n"+Path("docs/methodology/phase5_design.md").read_text(encoding="utf8"))
    figure("structure","One guest can save several recipients","Each recipient owns separate facts, gifts and occasions.",[
        ("Shopper → recipient","Opaque owner key · memory controls · local time zone"),
        ("Recipient → preference","Topic · signed strength · source session · review state"),
        ("Recipient → gift","Snapshot · request key · status · reaction"),
        ("Recipient → occasion","Date · annual rule · reminder lead")])
    figure("workflow","What carries into the next visit?","The active budget, exclusions and deadline stay in the current session.",[
        ("01   Match","Resolve a unique profile or ask the shopper to choose."),
        ("02   Rank","Exclude known gifts. Apply current instructions and history."),
        ("03   Capture","Save proposed topics only on request. Ignore passes."),
        ("04   Review","Confirm, correct or reject before treating a topic as fact.")])
    figure("evidence","Evidence and confirmation","Confirmed values take precedence within the same interest group.",[
        ("Confirmed","Stable until corrected or withdrawn. No time decay."),
        ("Suggested","Conversation 0.55 · positive swipe 0.45 · selection 0.75"),
        ("Optional decay","Confidence × reliability × 2^(−age / half-life)"),
        ("Rejected or superseded","Retain the review state. Assign no ranking influence.")])
    figure("occasions","From a saved date to gift discovery","Only shopper-entered occasions appear. No outbound messaging.",[
        ("01   Enter","Choose an event, optional annual start year and lead."),
        ("02   Resolve","Use local date. Leap birthdays use the last day of February."),
        ("03   Preview","Show previous gifts and up to three eligible ideas."),
        ("04   Act","Start a fresh session or download an all-day calendar event.")])
    for key,title,field in [("evolution","Dominant interest match",5),("quality","Final shortlist utility",1),("memory","Initial shortlist utility",0)]:
        figure(key,title,"Held-out mean across 64 fictional recipients per visit.",series=[
            (k,data[k][:,:,field].mean(0)) for k in ("none","confirmed","weighted","decay")])
    figure("drift","Initial utility as interests change","Confidence weighting · eight recipients per trajectory · abrupt shift at visit four.",
           series=[(g,data["weighted"][i::8,:,0].mean(0)) for i,g in enumerate(GROUPS[:3])])


if __name__=="__main__":
    main()
