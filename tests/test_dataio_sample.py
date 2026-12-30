import json
from pathlib import Path

import pytest

from zakatcalc.calculator import calculate_zakat
from zakatcalc.dataio import (
    export_report,
    input_from_dict,
    load_input_csv,
    load_input_json,
)
from zakatcalc.sample import sample_household, sample_shopkeeper

DATA = Path(__file__).resolve().parents[1] / "data"
BASE = {"gold_rate_per_gram": "24000", "silver_rate_per_gram": "320"}


def test_load_sample_household_csv():
    result = calculate_zakat(load_input_csv(DATA / "sample_household.csv"))
    expected = calculate_zakat(sample_household())
    assert result.zakat_due == expected.zakat_due
    assert result.eligible is True


def test_load_sample_shopkeeper_csv():
    result = calculate_zakat(load_input_csv(DATA / "sample_shopkeeper.csv"))
    expected = calculate_zakat(sample_shopkeeper())
    assert result.zakat_due == expected.zakat_due
    assert result.breakdown["business_inventory"] == 1450000


def test_input_from_dict_defaults():
    zakat_input = input_from_dict({**BASE, "cash": "1000000"})
    assert zakat_input.nisab_basis == "silver"
    assert zakat_input.hawl_completed is True
    assert calculate_zakat(zakat_input).zakat_due == 25000


def test_input_from_dict_bool_strings():
    zakat_input = input_from_dict({**BASE, "cash": "1000000", "hawl_completed": "false"})
    assert zakat_input.hawl_completed is False


def test_input_from_dict_unknown_key():
    with pytest.raises(ValueError, match="unknown"):
        input_from_dict({**BASE, "bitcoin": "5"})


def test_input_from_dict_missing_rates():
    with pytest.raises(ValueError, match="missing"):
        input_from_dict({"cash": "1000"})


def test_csv_duplicate_key(tmp_path):
    path = tmp_path / "dup.csv"
    path.write_text("key,value\ncash,1\ncash,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate"):
        load_input_csv(path)


def test_csv_missing_key_column(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("item,amount\ncash,1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_input_csv(path)


def test_json_round_trip_and_export(tmp_path):
    src = tmp_path / "input.json"
    src.write_text(json.dumps({**BASE, "cash": 1000000}), encoding="utf-8")
    result = calculate_zakat(load_input_json(src))
    out = export_report(result, tmp_path / "report.json")
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["zakat_due_pkr"] == 25000.00
    assert "not a fatwa" in report["disclaimer"]


def test_samples_eligible_with_positive_due():
    for sample in (sample_household(), sample_shopkeeper()):
        result = calculate_zakat(sample)
        assert result.eligible is True
        assert result.zakat_due > 0
