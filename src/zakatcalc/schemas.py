"""Pydantic schemas for the FastAPI layer (core logic stays stdlib-only)."""
from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

from .calculator import ZakatInput
from .models import Assets, Liabilities, MetalRates


class CalculateIn(BaseModel):
    cash: Decimal = Field(default=Decimal(0), ge=0)
    bank_balances: Decimal = Field(default=Decimal(0), ge=0)
    gold_grams: Decimal = Field(default=Decimal(0), ge=0)
    gold_karat: int = 24
    silver_grams: Decimal = Field(default=Decimal(0), ge=0)
    business_inventory: Decimal = Field(default=Decimal(0), ge=0)
    receivables: Decimal = Field(default=Decimal(0), ge=0)
    receivables_collectible_fraction: Decimal = Field(default=Decimal(1), ge=0, le=1)
    investments: Decimal = Field(default=Decimal(0), ge=0)
    investments_zakatable_fraction: Decimal = Field(default=Decimal(1), ge=0, le=1)
    rental_income_held: Decimal = Field(default=Decimal(0), ge=0)
    other_assets: Decimal = Field(default=Decimal(0), ge=0)
    immediate_debts: Decimal = Field(default=Decimal(0), ge=0)
    long_term_loans: Decimal = Field(default=Decimal(0), ge=0)
    include_long_term_loans: bool = False
    gold_rate_per_gram: Decimal = Field(gt=0)
    silver_rate_per_gram: Decimal = Field(gt=0)
    nisab_basis: Literal["silver", "gold"] = "silver"
    hawl_completed: bool = True

    def to_input(self) -> ZakatInput:
        return ZakatInput(
            assets=Assets(
                cash=self.cash, bank_balances=self.bank_balances,
                gold_grams=self.gold_grams, gold_karat=self.gold_karat,
                silver_grams=self.silver_grams,
                business_inventory=self.business_inventory,
                receivables=self.receivables,
                receivables_collectible_fraction=self.receivables_collectible_fraction,
                investments=self.investments,
                investments_zakatable_fraction=self.investments_zakatable_fraction,
                rental_income_held=self.rental_income_held,
                other_assets=self.other_assets,
            ),
            liabilities=Liabilities(
                immediate_debts=self.immediate_debts,
                long_term_loans=self.long_term_loans,
                include_long_term_loans=self.include_long_term_loans,
            ),
            rates=MetalRates(
                gold_rate_per_gram=self.gold_rate_per_gram,
                silver_rate_per_gram=self.silver_rate_per_gram,
            ),
            nisab_basis=self.nisab_basis,
            hawl_completed=self.hawl_completed,
        )


class UshrIn(BaseModel):
    produce_kg: Decimal = Field(ge=0)
    irrigation: Literal["rain_fed", "irrigated", "mixed"] = "rain_fed"
    price_per_kg: Decimal | None = Field(default=None, ge=0)
    produce_value_pkr: Decimal | None = Field(default=None, ge=0)
    threshold_kg: Decimal = Field(default=Decimal(653), gt=0)


class PlanIn(BaseModel):
    total_due: Decimal = Field(ge=0)
    months: int = Field(default=12, ge=1)
    already_paid: Decimal = Field(default=Decimal(0), ge=0)
