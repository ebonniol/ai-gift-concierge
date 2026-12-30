"""Local-only comparison and eligibility sidecar. Do not publish private labels."""
import json
import re
from collections import Counter
from pathlib import Path

from scripts.catalog import OUT, demo, save

FLAGS = {
    "sensitive": r"personal care|incontinence|pee pads?|sanitary|menstrual|tampons?|intimate|feminine|diapers?|adult briefs|deodorant|condoms?",
    "medicine": r"medicine|medicinal|syrup|throat|pain relief|supplements?|vitamins?|tablets?|capsules?|ibuprofen|ointment|aspirin|cough",
    "medical": r"medical|blood pressure|glucose|compression|arthritis|wheelchair|thermometer|stethoscope|hearing aid|catheter|orthopedic",
    "weapon": r"knives|knife|guns?|pistol|rifles?|ammo|ammunition|sword|crossbow|firearm|hunting|blades?|pepper spray|archery",
    "other": r"tobacco|alcohol|vape|adult only|sex toys?|pesticide|poison|weight loss",
}


def eligibility(p: dict) -> dict:
    text = f"{p['title']} {p.get('category') or ''}"
    flags = [k for k, rule in FLAGS.items() if re.search(r"\b(?:" + rule + r")\b", text, re.I)]
    # Unreviewed historical rows remain gated even if the rules miss an unsafe item.
    return {"id": p["id"], "flags": flags, "eligible": bool(p["synthetic"] and not flags)}


def main() -> None:
    products = demo()
    save(Path("data/fixtures/demo.json"), products)
    history = json.loads((OUT/"historical.json").read_text("utf8")) if (OUT/"historical.json").exists() else []
    results = [eligibility(p) for p in history + products]
    save(OUT/"eligibility.json", results)
    print(len(products), sum(r["eligible"] for r in results), Counter(f for r in results for f in r["flags"]))
    path = Path("private/blind_review.json")
    if not path.exists():
        return
    labels = json.loads(path.read_text("utf-8-sig"))
    predictions = {p["source_id"]: p["interests"][0] for p in history}
    assert len({x["source_id"] for x in labels}) == len(labels)
    counts = Counter()
    for row in labels:
        key, label = row["source_id"], row["human_label"]
        pred = predictions.get(key)
        state = "missing" if not pred else "unknown" if label in (None, "unsure", "") else "agree" if pred == label else "different"
        counts[state] += 1
        if state != "agree":
            print(key, pred, label)
    print(counts)


if __name__ == "__main__":
    main()
