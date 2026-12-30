from decimal import Decimal

import pytest

from zakatcalc.calculator import asset_breakdown, calculate_zakat
from zakatcalc.models import Assets, Liabilities, MetalRates
from zakatcalc.nisab import nisab_report, nisab_value

from conftest import make_input


def test_silver_nisab_value(rates):
    assert nisab_value(rates, "silver") == Decimal("195955.20")


def test_gold_nisab_value(rates):
    assert nisab_value(rates, "gold") == Decimal("2099520.00")


def test_nisab_report_difference(rates):
    report = nisab_report(rates)
    assert report["difference_pkr"] == pytest.approx(2099520.00 - 195955.20)
    assert report["gold_nisab_grams"] == 87.48
    assert report["silver_nisab_grams"] == 612.36


def test_nisab_invalid_basis(rates):
    with pytest.raises(ValueError):
        nisab_value(rates, "platinum")


@pytest.mark.parametrize("gold,silver", [("0", "320"), ("24000", "0"), ("-1", "320")])
def test_rates_must_be_positive(gold, silver):
    with pytest.raises(ValueError):
        MetalRates(Decimal(gold), Decimal(silver))


def test_exactly_at_nisab_is_eligible():
    result = calculate_zakat(make_input(Assets(cash=Decimal("195955.20"))))
    assert result.eligible is True
    assert result.zakat_due == Decimal("4898.88")
    assert result.shortfall_pkr == Decimal("0.00")


def test_one_paisa_below_nisab_not_eligible():
    result = calculate_zakat(make_input(Assets(cash=Decimal("195955.19"))))
    assert result.eligible is False
    assert result.zakat_due == Decimal("0.00")
    assert result.shortfall_pkr == Decimal("0.01")
    assert "below" in result.reason


def test_cash_one_million_silver_basis():
    result = calculate_zakat(make_input(Assets(cash=Decimal("1000000"))))
    assert result.zakat_due == Decimal("25000.00")


def test_cash_one_million_gold_basis_below_nisab():
    result = calculate_zakat(make_input(Assets(cash=Decimal("1000000")), basis="gold"))
    assert result.eligible is False
    assert result.zakat_due == Decimal("0.00")
    assert result.shortfall_pkr == Decimal("1099520.00")


def test_hawl_false_no_zakat_even_above_nisab():
    result = calculate_zakat(make_input(Assets(cash=Decimal("5000000")), hawl=False))
    assert result.eligible is False
    assert result.zakat_due == Decimal("0.00")
    assert "hawl" in result.reason


def test_hawl_false_below_nisab_reason_is_nisab():
    result = calculate_zakat(make_input(Assets(cash=Decimal("100")), hawl=False))
    assert "below" in result.reason


@pytest.mark.parametrize(
    "karat,pure_grams,value",
    [(24, "24", "576000.00"), (22, "22", "528000.00"),
     (21, "21", "504000.00"), (18, "18", "432000.00")],
)
def test_karat_conversion(rates, karat, pure_grams, value):
    assets = Assets(gold_grams=Decimal("24"), gold_karat=karat)
    assert assets.pure_gold_grams == Decimal(pure_grams)
    assert asset_breakdown(assets, rates)["gold"] == Decimal(value)


def test_invalid_karat_rejected():
    with pytest.raises(ValueError):
        Assets(gold_grams=Decimal("10"), gold_karat=20)


def test_silver_value(rates):
    breakdown = asset_breakdown(Assets(silver_grams=Decimal("100")), rates)
    assert breakdown["silver"] == Decimal("32000.00")


def test_debts_deducted():
    result = calculate_zakat(make_input(
        Assets(cash=Decimal("1000000")),
        Liabilities(immediate_debts=Decimal("200000")),
    ))
    assert result.net_wealth == Decimal("800000.00")
    assert result.zakat_due == Decimal("20000.00")


def test_debts_floor_net_at_zero():
    result = calculate_zakat(make_input(
        Assets(cash=Decimal("100000")),
        Liabilities(immediate_debts=Decimal("999999")),
    ))
    assert result.net_wealth == Decimal("0.00")
    assert result.zakat_due == Decimal("0.00")


def test_long_term_loan_excluded_by_default():
    result = calculate_zakat(make_input(
        Assets(cash=Decimal("1000000")),
        Liabilities(long_term_loans=Decimal("900000")),
    ))
    assert result.deductible_liabilities == Decimal("0.00")
    assert result.zakat_due == Decimal("25000.00")


def test_long_term_loan_included_when_configured():
    result = calculate_zakat(make_input(
        Assets(cash=Decimal("1000000")),
        Liabilities(long_term_loans=Decimal("900000"), include_long_term_loans=True),
    ))
    assert result.net_wealth == Decimal("100000.00")
    assert result.eligible is False


def test_receivables_collectible_fraction(rates):
    assets = Assets(receivables=Decimal("400000"),
                    receivables_collectible_fraction=Decimal("0.85"))
    assert asset_breakdown(assets, rates)["receivables_collectible"] == Decimal("340000.00")


def test_investments_zakatable_fraction(rates):
    assets = Assets(investments=Decimal("300000"),
                    investments_zakatable_fraction=Decimal("0.4"))
    assert asset_breakdown(assets, rates)["investments_zakatable"] == Decimal("120000.00")


def test_all_categories_sum_to_gross(rates):
    assets = Assets(
        cash=Decimal("1000"), bank_balances=Decimal("2000"),
        silver_grams=Decimal("10"), business_inventory=Decimal("3000"),
        rental_income_held=Decimal("4000"), other_assets=Decimal("5000"),
    )
    result = calculate_zakat(make_input(assets))
    assert result.gross_assets == sum(result.breakdown.values())
    assert result.gross_assets == Decimal("18200.00")  # 1000+2000+3200+3000+4000+5000


def test_rounding_to_paisa_half_up():
    # 195,955.20 nisab; net 200,000.20 -> 2.5% = 5,000.005 -> 5,000.01 half-up
    result = calculate_zakat(make_input(Assets(cash=Decimal("200000.20"))))
    assert result.zakat_due == Decimal("5000.01")


@pytest.mark.parametrize("kwargs", [
    {"cash": Decimal("-1")}, {"bank_balances": Decimal("-5")},
    {"gold_grams": Decimal("-1")}, {"business_inventory": Decimal("-1")},
    {"receivables_collectible_fraction": Decimal("1.5")},
    {"investments_zakatable_fraction": Decimal("-0.1")},
])
def test_negative_or_bad_fraction_assets_rejected(kwargs):
    with pytest.raises(ValueError):
        Assets(**kwargs)


@pytest.mark.parametrize("kwargs", [
    {"immediate_debts": Decimal("-1")}, {"long_term_loans": Decimal("-1")},
])
def test_negative_liabilities_rejected(kwargs):
    with pytest.raises(ValueError):
        Liabilities(**kwargs)


def test_invalid_basis_rejected():
    with pytest.raises(ValueError):
        make_input(Assets(cash=Decimal("1")), basis="copper")


def test_result_to_dict_shape_and_disclaimer():
    data = calculate_zakat(make_input(Assets(cash=Decimal("1000000")))).to_dict()
    assert data["zakat_due_pkr"] == 25000.00
    assert data["nisab_basis"] == "silver"
    assert "not a fatwa" in data["disclaimer"]
    assert set(data["breakdown"]) == {
        "cash", "bank_balances", "gold", "silver", "business_inventory",
        "receivables_collectible", "investments_zakatable",
        "rental_income_held", "other_assets",
    }
