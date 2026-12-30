"""Render aggregate-only SVGs and score a fixed, agent-reviewed sample."""
import json
from pathlib import Path
from scripts.catalog import OUT, save

# Three hash-ordered listings per predicted branch. None means insufficient evidence.
LABELS = {
    "Technology": "55503615 453482624 291123783",
    "Kitchen": "435631179 648944069",
    "Gardening": "40590324 55503005",
    "Games": "48195253 732752122 256600491 859210146",
    "Books": "678997250 53108134",
    "Arts": "634450842 174543562",
    "Travel": "38091933 728650822 34770984",
    "Sentimental": "46861473 545839644 630872033",
    "Beauty": "292816401 275503081 779370529",
    "Fashion": "386305444 104602463 393926797",
    "Home": "517184903 49950546 188463462",
    "Sports": "31981812 136625021 167524608",
    "Other": "398790119 267937666",
    None: "19800642",
}


def draw(name: str, title: str, body: list[str]) -> None:
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 590">',
           '<rect width="920" height="590" fill="#f5f7f5"/>',
           '<g font-family="Arial,sans-serif" font-size="16" fill="#153651">',
           f'<text x="32" y="46" font-size="25" font-weight="bold">{title}</text>',
           *body, '</g></svg>']
    for folder in ("outputs/figures", "portfolio/diagrams"):
        Path(folder, name+".svg").write_text("\n".join(svg)+"\n", encoding="utf8", newline="\n")


def main() -> None:
    products = {p["source_id"]: p for p in json.loads((OUT/"historical.json").read_text("utf8"))}
    review = [{"key": key, "label": label, "prediction": products[key]["interests"][0]}
              for label, ids in LABELS.items() for key in ids.split()]
    save(OUT/"review.json", review)
    blind = [{"source_id": key, "title": products[key]["title"],
              "description": products[key]["description"], "human_label": None}
             for key in sorted(r["key"] for r in review)]
    save(OUT/"blind_review.json", blind)
    print("Reviewed, labeled, agree:", len(review), sum(bool(r["label"]) for r in review),
          sum(r["prediction"] == r["label"] for r in review))
    stats = json.loads((OUT/"audit.json").read_text("utf8"))
    bars = []
    for i, (name, n) in enumerate(stats["selected"].items()):
        y = 95 + 36*i
        bars.extend([f'<text x="32" y="{y}">{name}</text>',
                     f'<rect x="180" y="{y-16}" width="{n*1.5}" height="20" fill="#12766e"/>',
                     f'<text x="{190+n*1.5}" y="{y}">{n}</text>'])
    bars.append('<text x="32" y="548">Primary rule match · capped at 400 per branch · historical US listings only</text>')
    draw("phase1_catalog", f'December 2019   /   {len(products):,} selected listings', bars)
    lines = ['<text x="32" y="78">Daily index, 0–100   /   Teal = raw   •   Orange = EWMA (0.5)   •   Gaps = unknown</text>']
    for i, (key, series) in enumerate(json.loads((OUT/"comparison.json").read_text("utf8")).items()):
        x, y = 35+450*(i%2), 220+150*(i//2)
        lines.append(f'<text x="{x}" y="{y-110}">{key.title()}</text>')
        lines.append(f'<path d="M{x} {y-100} V{y} h385" fill="none" stroke="#acbabc"/>')
        for field, color in [("raw", "#12766e"), ("ema", "#ca591a")]:
            last = None
            for j, row in enumerate(series):
                v = row[field]
                point = None if v is None else f"{x+35*j} {y-v}"
                if point and last:
                    lines.append(f'<path d="M{last} L{point}" stroke="{color}" stroke-width="3"/>')
                if point:
                    lines.append(f'<circle cx="{x+35*j}" cy="{y-v}" r="2" fill="{color}"/>')
                last = point
    lines.append('<text x="32" y="565">Day 1 through 12 · illustrative scenarios only · shared scale</text>')
    draw("phase1_trends", "Synthetic trends   /   response to change", lines)


if __name__ == "__main__":
    main()
