"""Deterministic sample households (illustrative figures, not live rates)."""
from __future__ import annotations

from decimal import Decimal

from .calculator import ZakatInput
from .models import Assets, Liabilities, MetalRates

# Illustrative rates only — always enter the current market rate.
SAMPLE_RATES = MetalRates(
    gold_rate_per_gram=Decimal("24000"), silver_rate_per_gram=Decimal("320")
)


def sample_household() -> ZakatInput:
    """Salaried household: savings, some 22k jewellery, small debt."""
    return ZakatInput(
        assets=Assets(
            cash=Decimal("85000"),
            bank_balances=Decimal("640000"),
            gold_grams=Decimal("58.32"),  # 5 tola
            gold_karat=22,
            silver_grams=Decimal("116.64"),
            investments=Decimal("300000"),
            investments_zakatable_fraction=Decimal("0.4"),
            rental_income_held=Decimal("60000"),
        ),
        liabilities=Liabilities(immediate_debts=Decimal("45000")),
        rates=SAMPLE_RATES,
        nisab_basis="silver",
        hawl_completed=True,
    )


def sample_shopkeeper() -> ZakatInput:
    """Kirana shopkeeper: inventory and udhaar (receivables) dominate."""
    return ZakatInput(
        assets=Assets(
            cash=Decimal("180000"),
            bank_balances=Decimal("250000"),
            gold_grams=Decimal("23.328"),  # 2 tola
            gold_karat=22,
            business_inventory=Decimal("1450000"),
            receivables=Decimal("380000"),
            receivables_collectible_fraction=Decimal("0.85"),
        ),
        liabilities=Liabilities(
            immediate_debts=Decimal("220000"),
            long_term_loans=Decimal("900000"),
            include_long_term_loans=False,
        ),
        rates=SAMPLE_RATES,
        nisab_basis="silver",
        hawl_completed=True,
    )
