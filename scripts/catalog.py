"""Build separate local historical and fictional catalogs from the repository root."""
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Protocol

RAW = Path("data/raw/promptcloud.csv")
OUT = Path("data/processed")
SOURCE = "promptcloud-us-2019"
# Priority order resolves ambiguous primary categories. Each branch has two leaves.
RULES = {
    "Technology": {"Projection": "projectors?", "Devices": "electronics|headphones|speakers?|smartwatch|android tablets?|cameras?"},
    "Kitchen": {"Baking": "baking|bakeware|cake pans?", "Cooking": "kitchen|cookware|spatulas?|skillets?|blenders?"},
    "Gardening": {"Planting": "planters?|flower pots?|flower seeds?|vegetable seeds?", "Tools": "gardening|garden tools|pruners?|watering cans?"},
    "Games": {"Tabletop": "puzzles?|board games?|card games?|chess", "Play": "toys?|video games?|dolls?"},
    "Books": {"Reading": "books?|novels?", "Learning": "educational|learning|flash cards?|science kits?"},
    "Arts": {"Painting": "paintbrushes|watercolor|painting|canvas print", "Crafts": "crafts?|knitting|sewing|embroidery|sketchbooks?"},
    "Travel": {"Trips": "travel|luggage|suitcases?|backpacks?", "Outdoors": "camping|hiking|tents?|sleeping bags?|fishing"},
    "Sentimental": {"Keepsakes": "keepsakes?|personalized|photo frames?|scrapbooks?", "Novelty": "novelty|gag gifts?|party favors?"},
    "Beauty": {"Care": "personal care|skin care|shampoo|moisturizer", "Cosmetics": "beauty|makeup|lipstick|cosmetics"},
    "Fashion": {"Accessories": "jewelry|watches|scarves|handbags?|wallets?", "Apparel": "clothing|shirts?|pants|shoes|jackets?"},
    "Home": {"Decor": "home decor|candles?|vases?|rugs?", "Living": "bedding|blankets?|furniture|pillows?"},
    "Sports": {"Fitness": "fitness|yoga|exercise|dumbbells?", "Athletics": "sports|bikes?|cycling|baseball|football|basketball|soccer|tennis"},
}
PATTERNS = [(root, leaf, re.compile(r"\b(?:" + pattern + r")\b", re.I))
            for root, leaves in RULES.items() for leaf, pattern in leaves.items()]


class Enricher(Protocol):
    def propose(self, title: str, category: str) -> dict[str, tuple[str, float]]:
        """Optional reviewed inference only. Return field -> (value, confidence)."""
        ...


def classify(title: str, category: str) -> list[str]:
    text = category + " | " + title
    return [f"{root}/{leaf}" for root, leaf, regex in PATTERNS if regex.search(text)]


def cents(value: str, currency: str = "USD") -> int | None:
    if currency != "USD" or not re.fullmatch(r"\d{1,10}(?:\.\d{1,2})?", value.strip()):
        return None
    return int(Decimal(value) * 100) or None


def clean(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).split())


def normalize(row: dict) -> dict:
    if None in row or any(v is None for v in row.values()):
        raise ValueError("Malformed CSV row")
    fields = {k.lower().replace(" ", "_"): clean(v) for k, v in row.items()}
    title = fields["product_name"]
    match = re.search(r"/(\d+)/?(?:\?.*)?$", fields["product_url"])
    if not title or not match or not fields["uniq_id"]:
        raise ValueError("Missing title or identifier")
    stamp = datetime.strptime(fields["crawl_timestamp"], "%Y-%m-%d %H:%M:%S %z")
    price = cents(fields["sale_price"])
    if not price:
        raise ValueError("Invalid sale price")
    category = " > ".join(s.strip() for s in fields["category"].split("|") if s.strip())
    # Retain explicit size and pack tokens as hints only. No inferred parent links.
    hints = re.findall(r"\b(?:size\s*[:=-]?\s*(?:xxl|xl|xs|small|medium|large|[sml]|\d+)|pack of \d+|\d+[- ]pack)\b", title, re.I)
    return make(SOURCE, match[1], title, price, category, {
        "variant_hints": hints or None, "snapshot": stamp.isoformat(), "row_id": fields["uniq_id"],
        "item_number": fields["item_number"] or None, "reported_gtin": fields["gtin"] or None,
        "brand": fields["brand"] or None, "description": fields["description"] or None,
        "historical_list_minor": cents(fields["list_price"]),
        "historical_sale_minor": price, "simulated_price_minor": None,
    })


def make(source: str, key: str, title: str, price: int, category: str, extra: dict) -> dict:
    fake = source == "synthetic"
    paths = classify(title, category)
    roots = list(dict.fromkeys(p.split("/")[0] for p in paths))
    tags = {
        "practicality": {"Kitchen", "Home", "Travel", "Gardening"},
        "sentimentality": {"Sentimental"}, "novelty": {"Sentimental", "Games"},
        "entertainment": {"Games", "Books", "Sports"}, "personalization": {"Arts", "Sentimental"},
    }
    inferred = {
        "paths": paths, "interests": roots,
        "band": "under25" if price < 2500 else "25to75" if price < 7500 else "75plus",
        "orientation": "physical" if paths else None,
        "occasion": "housewarming" if "Home" in roots or "Kitchen" in roots else None,
        **{k: True if set(roots) & groups else None for k, groups in tags.items()},
    }
    record = dict(id=f"{source}:{key}", source=source, source_id=key, synthetic=fake,
                  title=title, category=category or None, currency="USD", market="US",
                  variant_of=None, age=None, quality=None, current_price_minor=None,
                  image=None, brand=None, description=None, snapshot=None,
                  historical_sale_minor=None, historical_list_minor=None,
                  inventory_simulated=1, delivery_days_simulated=5, **inferred)
    record.update(extra)
    record["provenance"] = {
        k: "unavailable" if v is None or v == [] else
        "inferred" if k in inferred or k == "id" else
        "synthetic" if fake or k.endswith("_simulated") else
        "inferred" if k == "currency" else "observed"
        for k, v in record.items()
    }
    return record


def save(path: Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")


def demo() -> list[dict]:
    names = ["Portable mini projector", "Baking spatula", "Ceramic planter", "Chess set",
             "Science kit", "Watercolor palette", "Camping tent", "Photo frame",
             "Lipstick", "Wallet", "Reading blanket", "Yoga mat"]
    original = [make("synthetic", str(i), name, price, "", {"simulated_price_minor": price})
            for i, (name, price) in enumerate(zip(names, [8900, 990, 2100, 3400, 2800, 1650,
                                                          10500, 1800, 1200, 2900, 4400, 2300]))]


    # Preserve the original IDs and add nineteen designs per branch.
    groups = [
        "Bluetooth speakers|Studio headphones|Pocket camera|Smartwatch|Mini projector",
        "Kitchen scale|Silicone spatula|Cast iron skillet|Baking mat|Countertop blender",
        "Balcony planter|Watering can|Garden tools set|Flower pot|Gardening gloves",
        "Chess board|Map puzzle|Card game|Board game|Wooden puzzle",
        "Science kit|Flash cards|Poetry book|Mystery novel|Learning journal",
        "Watercolor set|Sketchbook|Knitting kit|Embroidery hoop|Sewing case",
        "Travel organizer|Day backpack|Camping lantern|Hiking poles|Sleeping bag",
        "Photo frame|Keepsake box|Personalized notebook|Scrapbook|Novelty mug",
        "Makeup brush|Cosmetics pouch|Makeup mirror|Lipstick case|Beauty organizer",
        "Wallet|Handbag|Jewelry case|Running shoes|Cotton shirt",
        "Decorative vase|Woven blanket|Reading pillow|Scented candle|Area rug",
        "Yoga block|Fitness journal|Tennis bag|Soccer ball|Cycling gloves",
    ]
    for root, group in enumerate(groups):
        for j in range(19):
            title = ["Dawn", "Coastal", "Forest", "Midnight"][j//5] + " " + group.split("|")[j%5]
            price = 800 + (root*43 + j*17) % 145 * 100
            original.append(make("synthetic", f"design-{root}-{j}", title, price, "",
                                 {"simulated_price_minor": price}))
    return original


def unique(rows: list[dict], audit: Counter):
    seen = set()
    for row in rows:
        try:
            product = normalize(row)
        except ValueError as error:
            audit[str(error)] += 1
            continue
        if product["id"] in seen:
            audit["duplicate_id"] += 1
            continue
        seen.add(product["id"])
        yield product


def build() -> None:
    save(Path("data/fixtures/demo.json"), demo())
    with RAW.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = "Uniq Id,Crawl Timestamp,Product Url,Product Name,Description,List Price,Sale Price,Brand,Item Number,Gtin,Category".split(",")
        if not reader.fieldnames or set(required) - set(reader.fieldnames) or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("Unexpected PromptCloud headers")
        rows = list(reader)
    audit = Counter()
    buckets = defaultdict(list)
    for product in unique(rows, audit):
        if (product["category"] or "").split(" > ")[0] in {"Health", "Baby", "Household Essentials"}:
            audit["outside_scope"] += 1
            continue
        if not product["paths"]:
            audit["unclassified"] += 1
            continue
        buckets[product["interests"][0]].append(product)
    for group in buckets.values():
        group.sort(key=lambda p: hashlib.sha256(p["id"].encode()).digest())
    chosen = [p for root in RULES for p in buckets[root][:400]][:5000]
    prices = sorted(p["historical_sale_minor"] for p in chosen)
    stamps = sorted(r["Crawl Timestamp"] for r in rows)
    stats = dict(rows=len(rows), bytes=RAW.stat().st_size, sha256=hashlib.sha256(RAW.read_bytes()).hexdigest(),
                 dates=[stamps[0], stamps[-1]], missing={k: sum(not r[k].strip() for r in rows) for k in rows[0]},
                 gtin_url_equal=sum(r["Product Url"].split("?")[0].endswith("/" + r["Gtin"]) for r in rows),
                 repeated_names=len(rows)-len({clean(r["Product Name"]).casefold() for r in rows}),
                 exclusions=audit, eligible={k: len(buckets[k]) for k in RULES},
                 selected=Counter(p["interests"][0] for p in chosen), total=len(chosen),
                 variant_hints=sum(bool(p["variant_hints"]) for p in chosen), bands=Counter(p["band"] for p in chosen), multi=sum(len(p["interests"])>1 for p in chosen),
                 price_five=[prices[int((len(prices)-1)*q/4)] for q in range(5)] if prices else [])
    save(OUT / "historical.json", chosen)
    save(OUT / "audit.json", stats)
    print(json.dumps(stats))


if __name__ == "__main__":
    build()
