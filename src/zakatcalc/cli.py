"""Command-line interface: calculate / nisab / ushr / plan / demo."""
from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path

from .analytics import breakdown_percentages
from .calculator import calculate_zakat
from .dataio import export_report, load_input_csv, load_input_json
from .livestock import cattle_zakat, sheep_goat_zakat
from .messages import roman_urdu_plan_summary, roman_urdu_summary
from .models import Assets, Liabilities, MetalRates
from .nisab import nisab_report
from .planner import plan_instalments
from .sample import sample_household, sample_shopkeeper
from .ushr import calculate_ushr


def _print_json(data: dict) -> None:
    print(json.dumps(data, indent=2))


def _cmd_calculate(args: argparse.Namespace) -> int:
    if args.input:
        path = Path(args.input)
        zakat_input = load_input_csv(path) if path.suffix == ".csv" else load_input_json(path)
    else:
        zakat_input_assets = Assets(
            cash=Decimal(args.cash), bank_balances=Decimal(args.bank),
            gold_grams=Decimal(args.gold_grams), gold_karat=args.gold_karat,
            silver_grams=Decimal(args.silver_grams),
            business_inventory=Decimal(args.inventory),
            receivables=Decimal(args.receivables),
            receivables_collectible_fraction=Decimal(args.receivables_fraction),
            investments=Decimal(args.investments),
            investments_zakatable_fraction=Decimal(args.investments_fraction),
            rental_income_held=Decimal(args.rental), other_assets=Decimal(args.other),
        )
        from .calculator import ZakatInput

        zakat_input = ZakatInput(
            assets=zakat_input_assets,
            liabilities=Liabilities(
                immediate_debts=Decimal(args.debts),
                long_term_loans=Decimal(args.long_term_loans),
                include_long_term_loans=args.include_long_term,
            ),
            rates=MetalRates(Decimal(args.gold_rate), Decimal(args.silver_rate)),
            nisab_basis=args.basis,
            hawl_completed=not args.no_hawl,
        )
    result = calculate_zakat(zakat_input)
    if args.export:
        export_report(result, args.export)
    _print_json({**result.to_dict(), "breakdown_percentages": breakdown_percentages(result)})
    print(roman_urdu_summary(result))
    return 0


def _cmd_demo(_args: argparse.Namespace) -> int:
    for name, zakat_input in (
        ("Sample household", sample_household()),
        ("Sample shopkeeper", sample_shopkeeper()),
    ):
        result = calculate_zakat(zakat_input)
        print(f"=== {name} ===")
        _print_json(result.to_dict())
        print(roman_urdu_summary(result))
        plan = plan_instalments(result.zakat_due, months=12)
        print(roman_urdu_plan_summary(plan))
        print()
    print("Livestock example:", sheep_goat_zakat(85).due_description,
          cattle_zakat(45).due_description)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="zakat-calculator", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    calc = sub.add_parser("calculate", help="Calculate monetary zakat")
    calc.add_argument("--input", help="CSV or JSON file with key,value figures")
    calc.add_argument("--export", help="Write JSON report to this path")
    calc.add_argument("--cash", default="0")
    calc.add_argument("--bank", default="0")
    calc.add_argument("--gold-grams", default="0")
    calc.add_argument("--gold-karat", type=int, default=24)
    calc.add_argument("--silver-grams", default="0")
    calc.add_argument("--inventory", default="0")
    calc.add_argument("--receivables", default="0")
    calc.add_argument("--receivables-fraction", default="1")
    calc.add_argument("--investments", default="0")
    calc.add_argument("--investments-fraction", default="1")
    calc.add_argument("--rental", default="0")
    calc.add_argument("--other", default="0")
    calc.add_argument("--debts", default="0")
    calc.add_argument("--long-term-loans", default="0")
    calc.add_argument("--include-long-term", action="store_true")
    calc.add_argument("--gold-rate", default="24000", help="PKR per gram of pure gold")
    calc.add_argument("--silver-rate", default="320", help="PKR per gram of silver")
    calc.add_argument("--basis", choices=["silver", "gold"], default="silver")
    calc.add_argument("--no-hawl", action="store_true", help="Hawl not yet completed")
    calc.set_defaults(func=_cmd_calculate)

    nisab = sub.add_parser("nisab", help="Show gold and silver nisab in PKR")
    nisab.add_argument("--gold-rate", default="24000")
    nisab.add_argument("--silver-rate", default="320")
    nisab.set_defaults(
        func=lambda a: (_print_json(nisab_report(MetalRates(Decimal(a.gold_rate), Decimal(a.silver_rate)))), 0)[1]
    )

    ushr = sub.add_parser("ushr", help="Calculate ushr on produce")
    ushr.add_argument("--kg", required=True)
    ushr.add_argument("--irrigation", choices=["rain_fed", "irrigated", "mixed"], default="rain_fed")
    ushr.add_argument("--price-per-kg")
    ushr.add_argument("--value", help="Total produce value in PKR")
    ushr.add_argument("--threshold-kg", default="653")
    ushr.set_defaults(
        func=lambda a: (_print_json(calculate_ushr(a.kg, a.irrigation, a.price_per_kg, a.value, a.threshold_kg).to_dict()), 0)[1]
    )

    plan = sub.add_parser("plan", help="Split zakat due into instalments")
    plan.add_argument("--due", required=True)
    plan.add_argument("--months", type=int, default=12)
    plan.add_argument("--paid", default="0")
    plan.set_defaults(
        func=lambda a: (_print_json(plan_instalments(a.due, a.months, a.paid).to_dict()), 0)[1]
    )

    demo = sub.add_parser("demo", help="Run the sample household and shopkeeper")
    demo.set_defaults(func=_cmd_demo)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
