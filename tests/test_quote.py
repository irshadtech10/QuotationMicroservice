import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.utils import compute_line_totals

client = TestClient(app)

def test_compute_line_totals_basic():
    class Item:
        def __init__(self, sku, qty, unit_cost, margin_pct):
            self.sku = sku
            self.qty = qty
            self.unit_cost = unit_cost
            self.margin_pct = margin_pct

    items = [
        Item("A", 10, 100.0, 10),
        Item("B", 5, 50.0, 20)
    ]
    res = compute_line_totals(items)
    assert len(res) == 2
    assert res[0]["line_total"] == pytest.approx(100.0 * 1.10 * 10)
    assert res[1]["line_total"] == pytest.approx(50.0 * 1.20 * 5)

def test_quote_endpoint_minimal():
    payload = {
        "client": {"name": "Gulf Eng.", "contact": "omar@client.com", "lang": "en"},
        "currency": "SAR",
        "items": [
            {"sku": "ALR-SL-90W", "qty": 120, "unit_cost": 240.0, "margin_pct": 22},
            {"sku": "ALR-OBL-12V", "qty": 40, "unit_cost": 95.5, "margin_pct": 18}
        ],
        "delivery_terms": "DAP Dammam, 4 weeks",
        "notes": "Client asked for spec compliance with Tarsheed."
    }
    r = client.post("/quote", json=payload)
    assert r.status_code == 200
    j = r.json()
    assert "grand_total" in j
    assert "email_draft_en" in j and "email_draft_ar" in j
    assert len(j["items"]) == 2
