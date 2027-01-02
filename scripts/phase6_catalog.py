"""Project only approved fictional display fields and representative tile references."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INITIAL = (4, 6, 13, 15, 20, 25, 61, 35, 43, 45, 51, 60)


def project():
    rows = json.loads((ROOT / "data/fixtures/demo.json").read_text(encoding="utf8"))
    result = {}
    for r in rows:
        if r["synthetic"] is not True or r["source"] != "synthetic":
            raise ValueError("Demo listings only")
        key = r["id"].removeprefix("synthetic:")
        if key.startswith("design-"):
            group, variant = map(int, key.split("-")[1:])
            tile = group * 5 + variant % 5
        else:
            tile = INITIAL[int(key)]
        result[r["id"]] = dict(id=r["id"], title=r["title"], price=r["simulated_price_minor"],
                               tag=r["interests"][0], tile=tile, days=r["delivery_days_simulated"])
    return result


if __name__ == "__main__":
    (ROOT / "frontend/products.json").write_text(json.dumps(project(), indent=1) + "\n",
                                                encoding="utf8", newline="\n")
