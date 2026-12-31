"""Aggregate-only private screening. Never accessible through the web API."""
import json
from pathlib import Path
from backend.recommend import Catalog, Engine, Settings, ShoppingSession

def main() -> None:
    path = Path("private/eligible_history.json")
    if not path.exists():
        print("Blocked: no reviewed historical allowlist")
        return
    approved = {x["id"] for x in json.loads(path.read_text(encoding="utf-8-sig"))
                if x.get("approved") is True and x.get("reviewed_on") and x.get("reviewer")}
    rows = [p for p in json.loads(Path("data/processed/historical.json").read_text(encoding="utf8"))
            if p["id"] in approved and not p["synthetic"]]
    if not rows:
        print("No approved matching rows")
        return
    e = Engine(Catalog(rows,reviewed=True), ShoppingSession(), Settings())
    print("Local screening only", int(e.valid.sum()), dict(e.blocked))
    if e.valid.any():
        print("Mean cold score", float(e.scores()[e.valid].mean()))

if __name__ == "__main__":
    main()
