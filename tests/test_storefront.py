import json
from scripts.phase6_catalog import ROOT, project


def test_public_catalog_matches_fictional_fixture():
    expected = project()
    assert len(expected) == 240
    assert expected == json.loads((ROOT / "frontend/products.json").read_text(encoding="utf8"))
    for key, item in expected.items():
        assert key.startswith("synthetic:")
        assert 0 <= item["tile"] < 62
        assert (ROOT / f"frontend/public/art/{item['tile']//16}.png").is_file()
