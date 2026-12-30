"""Breakdown percentages and metal-rate sensitivity analysis."""
from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from .calculator import ZakatInput, ZakatResult, calculate_zakat
from .models import D, MetalRates, money


def breakdown_percentages(result: ZakatResult) -> dict[str, float]:
    """Each asset category as a percentage of gross zakatable assets."""
    if result.gross_assets == 0:
        return {k: 0.0 for k in result.breakdown}
    return {
        k: round(float(v / result.gross_assets * 100), 2)
        for k, v in result.breakdown.items()
    }


def sensitivity(
    zakat_input: ZakatInput,
    pct_changes: tuple[float, ...] = (-20, -10, 10, 20),
) -> list[dict]:
    """Re-run the calculation with gold/silver rates shifted by each %.

    Both the nisab and the value of metal holdings move with the rates, so
    eligibility itself can flip — that is exactly what this shows.
    """
    base = calculate_zakat(zakat_input)
    rows = []
    for pct in pct_changes:
        factor = Decimal(1) + D(pct) / Decimal(100)
        if factor <= 0:
            raise ValueError("pct change must be greater than -100")
        shifted = replace(
            zakat_input,
            rates=MetalRates(
                gold_rate_per_gram=money(zakat_input.rates.gold_rate_per_gram * factor),
                silver_rate_per_gram=money(zakat_input.rates.silver_rate_per_gram * factor),
            ),
        )
        result = calculate_zakat(shifted)
        rows.append(
            {
                "rate_change_pct": pct,
                "nisab_pkr": float(result.nisab_pkr),
                "net_wealth_pkr": float(result.net_wealth),
                "eligible": result.eligible,
                "zakat_due_pkr": float(result.zakat_due),
                "due_change_pkr": float(money(result.zakat_due - base.zakat_due)),
            }
        )
    return rows
