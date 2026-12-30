"""Core data models and money handling (pure standard library).

All money is handled with :class:`decimal.Decimal` and rounded to the paisa
(2 decimal places, ROUND_HALF_UP) at every reporting boundary, so results are
consistent across the CLI, API and dashboard.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

PAISA = Decimal("0.01")
ZERO = Decimal("0.00")

VALID_KARATS = (24, 22, 21, 18)


def D(value: object) -> Decimal:
    """Convert an int/float/str/Decimal to Decimal without float artefacts."""
    if isinstance(value, Decimal):
        return value
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"not a valid number: {value!r}") from exc


def money(value: object) -> Decimal:
    """Round a value to the paisa (2 dp, half-up)."""
    return D(value).quantize(PAISA, rounding=ROUND_HALF_UP)


def _non_negative(name: str, value: Decimal) -> Decimal:
    value = D(value)
    if value < 0:
        raise ValueError(f"{name} must not be negative (got {value})")
    return value


def _fraction(name: str, value: Decimal) -> Decimal:
    value = D(value)
    if value < 0 or value > 1:
        raise ValueError(f"{name} must be between 0 and 1 (got {value})")
    return value


@dataclass
class MetalRates:
    """User-supplied metal prices in PKR per gram (of pure metal)."""

    gold_rate_per_gram: Decimal
    silver_rate_per_gram: Decimal

    def __post_init__(self) -> None:
        self.gold_rate_per_gram = D(self.gold_rate_per_gram)
        self.silver_rate_per_gram = D(self.silver_rate_per_gram)
        if self.gold_rate_per_gram <= 0:
            raise ValueError("gold_rate_per_gram must be greater than 0")
        if self.silver_rate_per_gram <= 0:
            raise ValueError("silver_rate_per_gram must be greater than 0")


@dataclass
class Assets:
    """Zakatable assets. Personal-use items (home, car, household goods) are
    excluded by design — only enter wealth held for growth/trade/saving."""

    cash: Decimal = ZERO
    bank_balances: Decimal = ZERO
    gold_grams: Decimal = ZERO
    gold_karat: int = 24
    silver_grams: Decimal = ZERO
    business_inventory: Decimal = ZERO
    receivables: Decimal = ZERO
    receivables_collectible_fraction: Decimal = Decimal("1")
    investments: Decimal = ZERO
    investments_zakatable_fraction: Decimal = Decimal("1")
    rental_income_held: Decimal = ZERO
    other_assets: Decimal = ZERO

    def __post_init__(self) -> None:
        for field_name in (
            "cash", "bank_balances", "gold_grams", "silver_grams",
            "business_inventory", "receivables", "investments",
            "rental_income_held", "other_assets",
        ):
            setattr(self, field_name, _non_negative(field_name, getattr(self, field_name)))
        self.receivables_collectible_fraction = _fraction(
            "receivables_collectible_fraction", self.receivables_collectible_fraction
        )
        self.investments_zakatable_fraction = _fraction(
            "investments_zakatable_fraction", self.investments_zakatable_fraction
        )
        if int(self.gold_karat) not in VALID_KARATS:
            raise ValueError(
                f"gold_karat must be one of {VALID_KARATS} (got {self.gold_karat})"
            )
        self.gold_karat = int(self.gold_karat)

    @property
    def pure_gold_grams(self) -> Decimal:
        """Gold weight adjusted for purity, e.g. 22k is 22/24 pure."""
        return self.gold_grams * Decimal(self.gold_karat) / Decimal(24)


@dataclass
class Liabilities:
    """Debts. Immediate debts are deductible; long-term loans are only
    deducted when ``include_long_term_loans`` is switched on, because scholars
    differ on this — the choice is left configurable, not decided for you."""

    immediate_debts: Decimal = ZERO
    long_term_loans: Decimal = ZERO
    include_long_term_loans: bool = False

    def __post_init__(self) -> None:
        self.immediate_debts = _non_negative("immediate_debts", self.immediate_debts)
        self.long_term_loans = _non_negative("long_term_loans", self.long_term_loans)

    @property
    def deductible(self) -> Decimal:
        total = self.immediate_debts
        if self.include_long_term_loans:
            total += self.long_term_loans
        return money(total)
