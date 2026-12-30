import json
from collections import Counter
from datetime import timedelta

import pytest
from scripts import catalog as c, trends as t


def row():
    return dict(zip("Uniq Id,Crawl Timestamp,Product Url,Product Name,Description,List Price,Sale Price,Brand,Item Number,Gtin,Category".split(","),
                    ["record", "2019-12-18 10:20:52 +0000", "https://example.org/ip/item/123?q=x",
                     "  Yoga   mat ", "", "", "3.25", "", "", "123", "Sports | Fitness"]))


def test_schema(tmp_path, monkeypatch):
    bad = tmp_path/"bad.csv"
    bad.write_text("title\nmat", encoding="utf8")
    monkeypatch.setattr(c, "RAW", bad)
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError):
        c.build()


@pytest.mark.parametrize("price", ["", "0", "-1", "3.001", "NaN", "inf", "1e2"])
def test_price(price):
    assert c.cents(price) is None
    assert c.cents("1", "GBP") is None
    assert c.cents("12.30") == 1230


def test_normalize():
    p = c.normalize(row())
    assert p["title"] == "Yoga mat" and p["category"] == "Sports > Fitness"
    assert p["historical_sale_minor"] == 325 and p["current_price_minor"] is None
    assert p["provenance"]["historical_sale_minor"] == "observed"
    assert p["provenance"]["brand"] == "unavailable"
    assert p["provenance"]["inventory_simulated"] == "synthetic"
    assert p["snapshot"].startswith("2019") and not p["synthetic"]
    assert all(x["synthetic"] and x["historical_sale_minor"] is None for x in c.demo())


def test_ids():
    counts = Counter()
    items = list(c.unique([row(), row() | {"Product Name": "Changed"},
                           row() | {"Product Url": "https://example.org/ip/456"}], counts))
    assert [x["id"] for x in items] == [c.SOURCE+":123", c.SOURCE+":456"]
    assert counts["duplicate_id"] == 1


def test_branches_and_match():
    assert {p["interests"][0] for p in c.demo()} == set(c.RULES)
    assert len(c.classify("Travel chess", "")) == 2
    p = c.demo()[0]
    assert t.match("portable mini projectors", p) == "candidate"
    assert t.match("portable mini projectors", c.demo()[1]) == "unknown"
    assert t.match("projector", p, p["id"]) == "exact"


def test_scenarios():
    assert len(t.SERIES) == 6
    assert t.compare(t.SERIES["spike"])[5]["ema"] == 52.5
    assert t.compare([1, None, 3])[-1]["mean"] is None
    assert t.compare([0, 1])[-1]["growth"] is None
    r = t.fixtures()[-1]
    assert t.fresh(r, r.at+timedelta(days=4), timedelta(days=2)) is None
    assert t.fresh(r, r.at, timedelta(days=2)) == 9


def test_import(tmp_path):
    path = tmp_path/"test.json"
    row1 = t.fixtures()[0].model_dump(mode="json")
    for patch in [{"value": -1}, {"confidence": 2}, {"synthetic": False}, {"at": "yesterday"}, {"access": ""}]:
        with pytest.raises(ValueError):
            t.Observation.model_validate(row1 | patch)
    path.write_text(json.dumps([row1]), encoding="utf8")
    assert t.FileProvider(path).read()[0].value == 20
    for other in [row1, row1 | {"source": "external", "synthetic": False, "id": "z", "topic_id": "y"}]:
        path.write_text(json.dumps([row1, other]), encoding="utf8")
        with pytest.raises(ValueError):
            t.FileProvider(path).read()
