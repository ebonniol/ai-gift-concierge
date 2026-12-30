"""Score explicitly annotated fields. Unannotated fields are outside the denominator."""
from collections import Counter
from datetime import date
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from backend.conversation import ShoppingSession, ConversationMessage, turn


def evaluate(split: str) -> str:
    lines = Path("tests", split+".txt").read_text(encoding="utf8").splitlines()
    hits, counts = Counter(), Counter()
    questions = tp = fp = fn = 0
    times = []
    failures = []
    for index, line in enumerate(lines, 1):
        story, labels = line.split("|")
        gold = dict(pair.split("=") for pair in labels.split())
        s = ShoppingSession(today=date(2026, 12, 30))
        messages = story.split(" >> ")
        for message in messages:
            start = perf_counter_ns()
            s = turn(s, ConversationMessage(text=message))
            times.append((perf_counter_ns()-start)/1e6)
            questions += int(s.result.clarification is not None)
        r = s.request
        p, c = r.recipient, r.constraints
        def join(items):
            return ",".join(sorted(x.replace(" ", "_") for x in items)) or "-"
        actual = dict(relationship=p.relationship, name=p.name, age=p.age, occasion=r.occasion.kind,
                      likes=join(q.topic for q in p.preferences if q.polarity == "positive"),
                      dislikes=join(q.topic for q in p.preferences if q.polarity == "negative"),
                      min=c.minimum, max=c.maximum, deadline=c.deadline, style=r.style,
                      excluded=join(c.excluded), requested=join(c.requested), trend=str(c.trending).lower(),
                      owned=join(p.owned), previous=join(p.previous_gifts),
                      question=s.result.clarification.field if s.result.clarification else None)
        if "isolated" in gold:
            fresh = turn(ShoppingSession(today=s.today), ConversationMessage(text=messages[-1]))
            actual["isolated"] = str(s.request == fresh.request and s.history == fresh.history).lower()
        wrong = []
        for key, expected in gold.items():
            value = actual[key]
            got = "-" if value is None else str(value)
            expected = ",".join(sorted(expected.split(",")))
            counts[key] += 1
            hits[key] += int(expected == got)
            if key in {"likes", "dislikes", "excluded", "requested"}:
                a, b = set(expected.split(","))-{"-"}, set(got.split(","))-{"-"}
                tp += len(a & b)
                fp += len(b-a)
                fn += len(a-b)
            if expected != got:
                wrong.append(f"{key} expected {expected}, got {got}")
        for group, applies in {
            "budget_exact": bool({"min", "max"} & gold.keys()),
            "negation": bool({"excluded", "dislikes"} & gold.keys() and any(gold.get(k, "-") != "-" for k in ("excluded", "dislikes"))),
            "context": len(messages) > 1 and "isolated" not in gold,
            "all_fields": True,
        }.items():
            if applies:
                counts[group] += 1
                keys = {"budget_exact": {"min", "max"}, "negation": {"excluded", "dislikes", "likes"}}.get(group, gold.keys())
                hits[group] += int(not any(x.split()[0] in keys for x in wrong))
        if wrong:
            failures.append(f"- {index}. {story} ({'; '.join(wrong)})")
    groups = {"all_fields", "context", "negation", "budget_exact"}
    fields = counts.keys()-groups
    table = ["| Field or subset | Correct | Total | Accuracy |", "|---|---:|---:|---:|"]
    for key in sorted(counts):
        table.append(f"| {key} | {hits[key]} | {counts[key]} | {hits[key]/counts[key]:.1%} |")
    return "\n".join([f"## {split.title()} · {len(lines)} scenarios", "",
        f"Annotated fields {sum(hits[k] for k in fields)}/{sum(counts[k] for k in fields)}. "
        f"Questions {questions}/{len(times)} turns. Fixed four-question reference {4*len(lines)} prompts.",
        f"Set micro TP {tp}, FP {fp}, FN {fn}. Precision {tp/max(1,tp+fp):.1%}, recall {tp/max(1,tp+fn):.1%}, F1 {2*tp/max(1,2*tp+fp+fn):.1%}.",
        f"Local median {median(times):.3f} ms, p95 {sorted(times)[int(.95*len(times))]:.3f} ms.", "",
        *table, "", "### Errors by source line", "", *(failures or ["No labeled errors."])])


if __name__ == "__main__":
    report = """# Phase 2 extraction evaluation

Hand-authored synthetic English scenarios. Development and held-out files are separate. The held-out set was authored by the implementer and is not an independent user benchmark. Fixed anchor 2026-12-30. Only final annotated fields count. A dash means expected absence. Sets ignore order. Micro scores pool likes, dislikes, exclusions and requested topics. Other false positives may go unmeasured.

Budget exact tests all annotated limits in cents. Negation checks annotated preference and exclusion fields on negative cases. Context is strict final agreement on non-switch multi-turn cases. Isolation requires equality of the full request and visible history with a fresh final turn. The fixed reference assumes recipient, occasion, budget and interest questions for everyone. No questionnaire or satisfaction trial occurred. Timings include Python state transitions and validation, exclude HTTP, browser and network. Reruns change timings. Mock outputs are excluded.
"""
    report += "\n"+"\n\n".join(evaluate(k) for k in ("development", "heldout"))+"\n"
    for folder in ("outputs/reports", "portfolio/evaluation"):
        Path(folder, "phase2_evaluation_report.md").write_text(report, encoding="utf8", newline="\n")
    print(report)
