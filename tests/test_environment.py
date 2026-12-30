import json
from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import app


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


def test_fixture():
    path = Path(__file__).resolve().parents[1] / "data/fixtures/products.json"
    products = json.loads(path.read_text(encoding="utf-8"))
    assert products and len({p["id"] for p in products}) == len(products)
    for product in products:
        assert product["origin"] == "synthetic"
        assert type(product["price_minor"]) is int and product["price_minor"] >= 0
        assert product["currency"] == "USD"
