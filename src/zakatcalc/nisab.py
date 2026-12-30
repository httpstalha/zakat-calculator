"""Nisab thresholds.

The nisab is the minimum wealth on which zakat becomes due: 87.48 g of gold
(7.5 tola) or 612.36 g of silver (52.5 tola). Because silver is far cheaper
per gram, the silver nisab is a much lower PKR amount, so more people cross
it — many scholars recommend the silver basis for cash/savings as it benefits
the poor, while others use gold. Both are shown and the basis is configurable
(default: silver); this tool does not decide the ruling for you.
"""
from __future__ import annotations

from decimal import Decimal

from .models import MetalRates, money

GOLD_NISAB_GRAMS = Decimal("87.48")
SILVER_NISAB_GRAMS = Decimal("612.36")
ZAKAT_RATE = Decimal("0.025")  # 2.5%
BASES = ("silver", "gold")


def nisab_value(rates: MetalRates, basis: str = "silver") -> Decimal:
    """Nisab in PKR for the chosen basis at the supplied per-gram rates."""
    basis = basis.lower()
    if basis == "gold":
        return money(GOLD_NISAB_GRAMS * rates.gold_rate_per_gram)
    if basis == "silver":
        return money(SILVER_NISAB_GRAMS * rates.silver_rate_per_gram)
    raise ValueError(f"nisab basis must be one of {BASES} (got {basis!r})")


def nisab_report(rates: MetalRates) -> dict:
    """Both nisab values side by side, with the difference explained."""
    gold = nisab_value(rates, "gold")
    silver = nisab_value(rates, "silver")
    return {
        "gold_nisab_grams": float(GOLD_NISAB_GRAMS),
        "silver_nisab_grams": float(SILVER_NISAB_GRAMS),
        "gold_rate_per_gram": float(rates.gold_rate_per_gram),
        "silver_rate_per_gram": float(rates.silver_rate_per_gram),
        "gold_nisab_pkr": float(gold),
        "silver_nisab_pkr": float(silver),
        "difference_pkr": float(money(gold - silver)),
        "note": (
            "Silver nisab is the lower threshold, so more savers cross it; "
            "gold nisab is the higher threshold. Choose the basis you follow "
            "and confirm with a qualified scholar."
        ),
    }
