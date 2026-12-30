"""Monetary zakat calculation: 2.5% of net zakatable wealth at/above nisab,
once a lunar year (hawl) has passed on that wealth."""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from .models import ZERO, Assets, Liabilities, MetalRates, money
from .nisab import BASES, ZAKAT_RATE, nisab_value

DISCLAIMER = (
    "This is a calculation aid with configurable assumptions, not a fatwa. "
    "Please consult a qualified scholar for your personal ruling."
)


@dataclass
class ZakatInput:
    assets: Assets
    liabilities: Liabilities
    rates: MetalRates
    nisab_basis: str = "silver"
    hawl_completed: bool = True

    def __post_init__(self) -> None:
        self.nisab_basis = str(self.nisab_basis).lower()
        if self.nisab_basis not in BASES:
            raise ValueError(f"nisab_basis must be one of {BASES} (got {self.nisab_basis!r})")


@dataclass
class ZakatResult:
    breakdown: dict[str, Decimal]
    gross_assets: Decimal
    deductible_liabilities: Decimal
    net_wealth: Decimal
    nisab_pkr: Decimal
    nisab_basis: str
    hawl_completed: bool
    eligible: bool
    zakat_due: Decimal
    shortfall_pkr: Decimal
    reason: str
    disclaimer: str = field(default=DISCLAIMER)

    def to_dict(self) -> dict:
        return {
            "breakdown": {k: float(v) for k, v in self.breakdown.items()},
            "gross_assets_pkr": float(self.gross_assets),
            "deductible_liabilities_pkr": float(self.deductible_liabilities),
            "net_wealth_pkr": float(self.net_wealth),
            "nisab_pkr": float(self.nisab_pkr),
            "nisab_basis": self.nisab_basis,
            "hawl_completed": self.hawl_completed,
            "eligible": self.eligible,
            "zakat_rate": float(ZAKAT_RATE),
            "zakat_due_pkr": float(self.zakat_due),
            "shortfall_pkr": float(self.shortfall_pkr),
            "reason": self.reason,
            "disclaimer": self.disclaimer,
        }


def asset_breakdown(assets: Assets, rates: MetalRates) -> dict[str, Decimal]:
    """PKR value of each zakatable category, each rounded to the paisa."""
    return {
        "cash": money(assets.cash),
        "bank_balances": money(assets.bank_balances),
        "gold": money(assets.pure_gold_grams * rates.gold_rate_per_gram),
        "silver": money(assets.silver_grams * rates.silver_rate_per_gram),
        "business_inventory": money(assets.business_inventory),
        "receivables_collectible": money(
            assets.receivables * assets.receivables_collectible_fraction
        ),
        "investments_zakatable": money(
            assets.investments * assets.investments_zakatable_fraction
        ),
        "rental_income_held": money(assets.rental_income_held),
        "other_assets": money(assets.other_assets),
    }


def calculate_zakat(zakat_input: ZakatInput) -> ZakatResult:
    breakdown = asset_breakdown(zakat_input.assets, zakat_input.rates)
    gross = money(sum(breakdown.values(), ZERO))
    deductible = zakat_input.liabilities.deductible
    net = money(max(gross - deductible, ZERO))  # debts never take net below zero
    nisab = nisab_value(zakat_input.rates, zakat_input.nisab_basis)
    shortfall = money(max(nisab - net, ZERO))

    if net < nisab:
        eligible, due = False, ZERO
        reason = (
            f"Net wealth PKR {net:,.2f} is below the {zakat_input.nisab_basis} "
            f"nisab of PKR {nisab:,.2f} (short by PKR {shortfall:,.2f}), "
            "so no zakat is due on this wealth."
        )
    elif not zakat_input.hawl_completed:
        eligible, due = False, ZERO
        reason = (
            f"Net wealth PKR {net:,.2f} is at/above the {zakat_input.nisab_basis} "
            f"nisab of PKR {nisab:,.2f}, but a full lunar year (hawl) has not "
            "yet passed on it, so zakat is not due yet."
        )
    else:
        eligible = True
        due = money(net * ZAKAT_RATE)
        reason = (
            f"Net wealth PKR {net:,.2f} is at/above the {zakat_input.nisab_basis} "
            f"nisab of PKR {nisab:,.2f} and hawl is complete, so zakat is "
            f"2.5% of net wealth = PKR {due:,.2f}."
        )
    return ZakatResult(
        breakdown=breakdown,
        gross_assets=gross,
        deductible_liabilities=deductible,
        net_wealth=net,
        nisab_pkr=nisab,
        nisab_basis=zakat_input.nisab_basis,
        hawl_completed=zakat_input.hawl_completed,
        eligible=eligible,
        zakat_due=due,
        shortfall_pkr=shortfall,
        reason=reason,
    )
