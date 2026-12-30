from decimal import Decimal

import pytest

from zakatcalc.analytics import breakdown_percentages, sensitivity
from zakatcalc.calculator import calculate_zakat
from zakatcalc.messages import (
    english_summary,
    roman_urdu_plan_summary,
    roman_urdu_summary,
)
from zakatcalc.models import Assets
from zakatcalc.planner import plan_instalments

from conftest import make_input


@pytest.mark.parametrize("due,months", [
    ("10000", 3), ("25000", 12), ("4898.88", 7), ("0.01", 3), ("100", 1),
])
def test_plan_sums_exactly_to_due(due, months):
    plan = plan_instalments(Decimal(due), months=months)
    assert sum(plan.instalments) == Decimal(due)
    assert len(plan.instalments) == months


def test_plan_remainder_goes_to_first_instalments():
    plan = plan_instalments(Decimal("10000"), months=3)
    assert plan.instalments == [Decimal("3333.34"), Decimal("3333.33"), Decimal("3333.33")]


def test_plan_with_already_paid():
    plan = plan_instalments(Decimal("25000"), months=10, already_paid=Decimal("5000"))
    assert plan.remaining == Decimal("20000.00")
    assert sum(plan.instalments) == Decimal("20000.00")
    assert plan.progress_pct == 20.0


def test_plan_fully_paid():
    plan = plan_instalments(Decimal("25000"), months=12, already_paid=Decimal("25000"))
    assert plan.remaining == Decimal("0.00")
    assert all(i == 0 for i in plan.instalments)
    assert plan.progress_pct == 100.0


def test_plan_zero_due():
    plan = plan_instalments(Decimal("0"), months=12)
    assert plan.progress_pct == 100.0
    assert sum(plan.instalments) == 0


@pytest.mark.parametrize("kwargs", [
    {"total_due": Decimal("-1")},
    {"total_due": Decimal("100"), "months": 0},
    {"total_due": Decimal("100"), "already_paid": Decimal("101")},
    {"total_due": Decimal("100"), "already_paid": Decimal("-1")},
])
def test_plan_validation(kwargs):
    with pytest.raises(ValueError):
        plan_instalments(**kwargs)


def test_roman_urdu_summary_contains_amount():
    result = calculate_zakat(make_input(Assets(cash=Decimal("1000000"))))
    text = roman_urdu_summary(result)
    assert "25,000.00" in text
    assert "fatwa nahi" in text


def test_roman_urdu_summary_below_nisab():
    result = calculate_zakat(make_input(Assets(cash=Decimal("100000"))))
    text = roman_urdu_summary(result)
    assert "95,955.20" in text  # shortfall
    assert "wajib nahi" in text


def test_roman_urdu_summary_hawl_pending():
    result = calculate_zakat(make_input(Assets(cash=Decimal("1000000")), hawl=False))
    assert "hawl" in roman_urdu_summary(result)


def test_english_summary_contains_disclaimer():
    result = calculate_zakat(make_input(Assets(cash=Decimal("1000000"))))
    assert "not a fatwa" in english_summary(result)


def test_roman_urdu_plan_summary():
    plan = plan_instalments(Decimal("25000"), months=12, already_paid=Decimal("5000"))
    text = roman_urdu_plan_summary(plan)
    assert "20,000.00" in text
    assert "12" in text


def test_breakdown_percentages_sum_to_100():
    result = calculate_zakat(make_input(Assets(
        cash=Decimal("300000"), bank_balances=Decimal("700000"))))
    pcts = breakdown_percentages(result)
    assert pcts["cash"] == 30.0
    assert pcts["bank_balances"] == 70.0
    assert sum(pcts.values()) == pytest.approx(100.0)


def test_breakdown_percentages_empty():
    result = calculate_zakat(make_input(Assets()))
    assert all(v == 0.0 for v in breakdown_percentages(result).values())


def test_sensitivity_rate_increase_raises_silver_nisab():
    zakat_input = make_input(Assets(cash=Decimal("210000")))
    rows = {r["rate_change_pct"]: r for r in sensitivity(zakat_input)}
    # +20% silver rate: nisab 195,955.20 * 1.2 = 235,146.24 > 210,000 cash
    assert rows[20]["nisab_pkr"] == pytest.approx(235146.24)
    assert rows[20]["eligible"] is False
    assert rows[-20]["eligible"] is True


def test_sensitivity_gold_holdings_move_with_rate():
    zakat_input = make_input(Assets(gold_grams=Decimal("100")))
    rows = {r["rate_change_pct"]: r for r in sensitivity(zakat_input, (10,))}
    # gold 100g * 26,400 = 2,640,000 -> due 66,000 (base 60,000)
    assert rows[10]["zakat_due_pkr"] == pytest.approx(66000.00)
    assert rows[10]["due_change_pkr"] == pytest.approx(6000.00)
