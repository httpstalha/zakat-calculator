from decimal import Decimal

import pytest

from zakatcalc.livestock import cattle_zakat, sheep_goat_zakat
from zakatcalc.ushr import calculate_ushr


@pytest.mark.parametrize(
    "irrigation,expected_kg",
    [("rain_fed", "200.000"), ("irrigated", "100.000"), ("mixed", "150.000")],
)
def test_ushr_rates(irrigation, expected_kg):
    result = calculate_ushr(2000, irrigation)
    assert result.eligible is True
    assert result.ushr_kg == Decimal(expected_kg)


def test_ushr_value_from_price_per_kg():
    result = calculate_ushr(2000, "rain_fed", price_per_kg=120)
    assert result.ushr_value_pkr == Decimal("24000.00")


def test_ushr_value_from_total_value():
    result = calculate_ushr(2000, "irrigated", produce_value_pkr=500000)
    assert result.ushr_value_pkr == Decimal("25000.00")


def test_ushr_exactly_at_threshold():
    result = calculate_ushr(653, "rain_fed")
    assert result.eligible is True
    assert result.ushr_kg == Decimal("65.300")


def test_ushr_just_below_threshold():
    result = calculate_ushr("652.99", "rain_fed")
    assert result.eligible is False
    assert result.ushr_kg == Decimal("0")
    assert "below" in result.reason


def test_ushr_custom_threshold():
    assert calculate_ushr(500, "rain_fed", threshold_kg=400).eligible is True
    assert calculate_ushr(500, "rain_fed", threshold_kg=600).eligible is False


def test_ushr_no_price_gives_no_value():
    assert calculate_ushr(2000, "mixed").ushr_value_pkr is None


@pytest.mark.parametrize("kwargs", [
    {"produce_kg": -1},
    {"produce_kg": 2000, "irrigation": "drip"},
    {"produce_kg": 2000, "price_per_kg": -5},
    {"produce_kg": 2000, "threshold_kg": 0},
])
def test_ushr_validation(kwargs):
    with pytest.raises(ValueError):
        calculate_ushr(**kwargs)


@pytest.mark.parametrize(
    "count,due",
    [(0, {}), (39, {}), (40, {"sheep_or_goat": 1}), (120, {"sheep_or_goat": 1}),
     (121, {"sheep_or_goat": 2}), (200, {"sheep_or_goat": 2}),
     (201, {"sheep_or_goat": 3}), (300, {"sheep_or_goat": 3}),
     (301, {"sheep_or_goat": 4}), (400, {"sheep_or_goat": 4}),
     (500, {"sheep_or_goat": 5})],
)
def test_sheep_goat_table(count, due):
    result = sheep_goat_zakat(count)
    assert result.due_animals == due
    assert result.eligible is bool(due)


@pytest.mark.parametrize(
    "count,due",
    [(29, {}), (30, {"tabi_1_year": 1}), (39, {"tabi_1_year": 1}),
     (40, {"musinnah_2_year": 1}), (59, {"musinnah_2_year": 1}),
     (60, {"tabi_1_year": 2}), (70, {"tabi_1_year": 1, "musinnah_2_year": 1}),
     (80, {"musinnah_2_year": 2}), (90, {"tabi_1_year": 3}),
     (100, {"tabi_1_year": 2, "musinnah_2_year": 1}),
     (110, {"tabi_1_year": 1, "musinnah_2_year": 2}),
     (120, {"musinnah_2_year": 3})],
)
def test_cattle_table(count, due):
    result = cattle_zakat(count)
    assert result.due_animals == due
    assert result.eligible is bool(due)


def test_cattle_above_120_combines():
    result = cattle_zakat(150)  # 3 musinnah (120) + 1 tabi (30) covers 150
    assert result.due_animals == {"tabi_1_year": 1, "musinnah_2_year": 3}


@pytest.mark.parametrize("func", [sheep_goat_zakat, cattle_zakat])
def test_livestock_negative_rejected(func):
    with pytest.raises(ValueError):
        func(-5)
