"""Offline evaluation: deterministic scenarios with hand-checkable answers.

Each expected value below can be verified by hand from the stated rates
(gold PKR 24,000/g, silver PKR 320/g unless noted):
silver nisab = 612.36 x 320 = PKR 195,955.20
gold nisab   = 87.48 x 24,000 = PKR 2,099,520.00
"""
from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from zakatcalc.calculator import ZakatInput, calculate_zakat  # noqa: E402
from zakatcalc.livestock import cattle_zakat, sheep_goat_zakat  # noqa: E402
from zakatcalc.models import Assets, Liabilities, MetalRates  # noqa: E402
from zakatcalc.planner import plan_instalments  # noqa: E402
from zakatcalc.sample import sample_household, sample_shopkeeper  # noqa: E402
from zakatcalc.ushr import calculate_ushr  # noqa: E402

RATES = MetalRates(Decimal("24000"), Decimal("320"))


def monetary(assets: Assets, liabilities: Liabilities | None = None,
             basis: str = "silver", hawl: bool = True) -> Decimal:
    return calculate_zakat(ZakatInput(
        assets=assets, liabilities=liabilities or Liabilities(),
        rates=RATES, nisab_basis=basis, hawl_completed=hawl,
    )).zakat_due


def scenarios() -> list[tuple[str, object, object]]:
    return [
        # 1,000,000 cash -> 2.5% = 25,000
        ("cash 1,000,000 silver basis", monetary(Assets(cash=Decimal("1000000"))), Decimal("25000.00")),
        # exactly at silver nisab 195,955.20 -> 2.5% = 4,898.88
        ("exactly at silver nisab", monetary(Assets(cash=Decimal("195955.20"))), Decimal("4898.88")),
        # one paisa below nisab -> 0
        ("just below silver nisab", monetary(Assets(cash=Decimal("195955.19"))), Decimal("0.00")),
        # 1,000,000 below gold nisab 2,099,520 -> 0
        ("cash 1,000,000 gold basis", monetary(Assets(cash=Decimal("1000000")), basis="gold"), Decimal("0.00")),
        # hawl incomplete -> 0 even above nisab
        ("hawl incomplete", monetary(Assets(cash=Decimal("1000000")), hawl=False), Decimal("0.00")),
        # debts larger than assets -> net floored at 0 -> 0
        ("debts exceed assets", monetary(Assets(cash=Decimal("100000")), Liabilities(immediate_debts=Decimal("500000"))), Decimal("0.00")),
        # 24g of 24k gold = 576,000 -> 14,400
        ("24g pure gold", monetary(Assets(gold_grams=Decimal("24"), gold_karat=24)), Decimal("14400.00")),
        # 24g of 18k gold = 18g pure = 432,000 -> 10,800
        ("24g 18k gold", monetary(Assets(gold_grams=Decimal("24"), gold_karat=18)), Decimal("10800.00")),
        # receivables 400,000 at 50% collectible = 200,000 -> 5,000
        ("receivables half collectible", monetary(Assets(receivables=Decimal("400000"), receivables_collectible_fraction=Decimal("0.5"))), Decimal("5000.00")),
        # long-term loan excluded by default: 1,000,000 - 0 -> 25,000
        ("long-term loan excluded", monetary(Assets(cash=Decimal("1000000")), Liabilities(long_term_loans=Decimal("900000"))), Decimal("25000.00")),
        # long-term loan included: 1,000,000 - 900,000 = 100,000 below nisab -> 0
        ("long-term loan included", monetary(Assets(cash=Decimal("1000000")), Liabilities(long_term_loans=Decimal("900000"), include_long_term_loans=True)), Decimal("0.00")),
        # ushr rain-fed 2,000 kg at PKR 120/kg: 10% = 200 kg = 24,000
        ("ushr rain-fed", calculate_ushr(2000, "rain_fed", price_per_kg=120).ushr_value_pkr, Decimal("24000.00")),
        # ushr irrigated 2,000 kg: 5% = 100 kg
        ("ushr irrigated kg", calculate_ushr(2000, "irrigated").ushr_kg, Decimal("100.000")),
        # ushr mixed 1,000 kg: 7.5% = 75 kg
        ("ushr mixed kg", calculate_ushr(1000, "mixed").ushr_kg, Decimal("75.000")),
        # ushr below 653 kg threshold -> 0
        ("ushr below threshold", calculate_ushr(600, "rain_fed").ushr_kg, Decimal("0")),
        # livestock thresholds
        ("sheep 39", sheep_goat_zakat(39).due_animals, {}),
        ("sheep 40", sheep_goat_zakat(40).due_animals, {"sheep_or_goat": 1}),
        ("sheep 121", sheep_goat_zakat(121).due_animals, {"sheep_or_goat": 2}),
        ("cattle 30", cattle_zakat(30).due_animals, {"tabi_1_year": 1}),
        ("cattle 40", cattle_zakat(40).due_animals, {"musinnah_2_year": 1}),
        ("cattle 70", cattle_zakat(70).due_animals, {"tabi_1_year": 1, "musinnah_2_year": 1}),
        # planner: 10,000 over 3 months sums exactly (3,333.34 + 3,333.33 + 3,333.33)
        ("plan sums exactly", sum(plan_instalments(Decimal("10000"), months=3).instalments), Decimal("10000.00")),
        ("plan remainder first", plan_instalments(Decimal("10000"), months=3).instalments[0], Decimal("3333.34")),
        # samples are eligible and positive (sanity, exact values in tests)
        ("sample household eligible", calculate_zakat(sample_household()).eligible, True),
        ("sample shopkeeper eligible", calculate_zakat(sample_shopkeeper()).eligible, True),
    ]


def main() -> int:
    rows = scenarios()
    failures = []
    for name, got, expected in rows:
        ok = got == expected
        print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got!r}, expected {expected!r}")
        if not ok:
            failures.append(name)
    results = {
        "scenarios": len(rows),
        "passed": len(rows) - len(failures),
        "failed": failures,
        "note": "Deterministic hand-checkable scenarios; illustrative rates, not live market rates.",
    }
    Path(__file__).with_name("results.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )
    print(f"\n{results['passed']}/{len(rows)} scenarios passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
