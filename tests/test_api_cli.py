import json
from pathlib import Path

from fastapi.testclient import TestClient

from zakatcalc.api import app
from zakatcalc.cli import main

client = TestClient(app)
DATA = Path(__file__).resolve().parents[1] / "data"


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_nisab_endpoint():
    resp = client.get("/nisab", params={"gold_rate_per_gram": 24000,
                                        "silver_rate_per_gram": 320})
    assert resp.status_code == 200
    body = resp.json()
    assert body["silver_nisab_pkr"] == 195955.20
    assert body["gold_nisab_pkr"] == 2099520.00


def test_calculate_endpoint():
    resp = client.post("/calculate", json={
        "cash": 1000000, "gold_rate_per_gram": 24000, "silver_rate_per_gram": 320,
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["zakat_due_pkr"] == 25000.00
    assert body["eligible"] is True
    assert "25,000.00" in body["roman_urdu_summary"]
    assert body["breakdown_percentages"]["cash"] == 100.0


def test_calculate_endpoint_below_nisab():
    resp = client.post("/calculate", json={
        "cash": 1000, "gold_rate_per_gram": 24000, "silver_rate_per_gram": 320,
    })
    assert resp.json()["zakat_due_pkr"] == 0.0
    assert resp.json()["shortfall_pkr"] > 0


def test_calculate_endpoint_rejects_negative():
    resp = client.post("/calculate", json={
        "cash": -5, "gold_rate_per_gram": 24000, "silver_rate_per_gram": 320,
    })
    assert resp.status_code == 422


def test_calculate_endpoint_rejects_bad_karat():
    resp = client.post("/calculate", json={
        "gold_grams": 10, "gold_karat": 20,
        "gold_rate_per_gram": 24000, "silver_rate_per_gram": 320,
    })
    assert resp.status_code == 422


def test_ushr_endpoint():
    resp = client.post("/ushr", json={
        "produce_kg": 2000, "irrigation": "rain_fed", "price_per_kg": 120,
    })
    assert resp.status_code == 200
    assert resp.json()["ushr_value_pkr"] == 24000.00


def test_plan_endpoint_sums_exactly():
    resp = client.post("/plan", json={"total_due": 10000, "months": 3})
    assert resp.status_code == 200
    assert sum(resp.json()["instalments_pkr"]) == 10000.00


def test_livestock_endpoint():
    resp = client.get("/livestock", params={"sheep_goats": 85, "cattle": 45})
    body = resp.json()
    assert body["sheep_goats"]["due_animals"] == {"sheep_or_goat": 1}
    assert body["cattle"]["due_animals"] == {"musinnah_2_year": 1}


def test_cli_nisab(capsys):
    assert main(["nisab", "--gold-rate", "24000", "--silver-rate", "320"]) == 0
    assert json.loads(capsys.readouterr().out)["silver_nisab_pkr"] == 195955.20


def test_cli_calculate_flags(capsys):
    assert main(["calculate", "--cash", "1000000"]) == 0
    out = capsys.readouterr().out
    assert '"zakat_due_pkr": 25000.0' in out
    assert "25,000.00" in out  # Roman Urdu summary


def test_cli_calculate_csv_input(capsys):
    assert main(["calculate", "--input", str(DATA / "sample_shopkeeper.csv")]) == 0
    assert "zakat_due_pkr" in capsys.readouterr().out


def test_cli_ushr(capsys):
    assert main(["ushr", "--kg", "2000", "--irrigation", "irrigated",
                 "--price-per-kg", "120"]) == 0
    assert json.loads(capsys.readouterr().out)["ushr_kg"] == 100.0


def test_cli_plan(capsys):
    assert main(["plan", "--due", "10000", "--months", "3", "--paid", "1000"]) == 0
    body = json.loads(capsys.readouterr().out)
    assert body["remaining_pkr"] == 9000.00
    assert sum(body["instalments_pkr"]) == 9000.00


def test_cli_demo(capsys):
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "Sample household" in out
    assert "Sample shopkeeper" in out


def test_cli_invalid_input_returns_2(capsys):
    assert main(["calculate", "--cash", "-100"]) == 2
    assert "error" in capsys.readouterr().err
