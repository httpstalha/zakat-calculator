"""CSV/JSON import of a household's figures and JSON report export.

CSV format is simple ``key,value`` rows, e.g.::

    key,value
    cash,250000
    gold_grams,58.32
    gold_karat,22
    gold_rate_per_gram,24000
    silver_rate_per_gram,320
    nisab_basis,silver
    hawl_completed,true
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from .calculator import ZakatInput, ZakatResult
from .models import Assets, Liabilities, MetalRates

_ASSET_KEYS = {
    "cash", "bank_balances", "gold_grams", "gold_karat", "silver_grams",
    "business_inventory", "receivables", "receivables_collectible_fraction",
    "investments", "investments_zakatable_fraction", "rental_income_held",
    "other_assets",
}
_LIABILITY_KEYS = {"immediate_debts", "long_term_loans", "include_long_term_loans"}
_RATE_KEYS = {"gold_rate_per_gram", "silver_rate_per_gram"}
_OPTION_KEYS = {"nisab_basis", "hawl_completed"}
ALL_KEYS = _ASSET_KEYS | _LIABILITY_KEYS | _RATE_KEYS | _OPTION_KEYS
_BOOL_KEYS = {"hawl_completed", "include_long_term_loans"}


def _parse_bool(key: str, value: object) -> bool:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in ("true", "yes", "1"):
        return True
    if text in ("false", "no", "0"):
        return False
    raise ValueError(f"{key} must be true/false (got {value!r})")


def input_from_dict(data: dict) -> ZakatInput:
    """Build a ZakatInput from a flat dict (CSV rows or JSON object)."""
    unknown = set(data) - ALL_KEYS
    if unknown:
        raise ValueError(f"unknown key(s): {sorted(unknown)}; valid keys: {sorted(ALL_KEYS)}")
    missing_rates = _RATE_KEYS - set(data)
    if missing_rates:
        raise ValueError(f"missing required rate(s): {sorted(missing_rates)}")

    def pick(keys: set[str]) -> dict:
        out = {}
        for key in keys & set(data):
            out[key] = _parse_bool(key, data[key]) if key in _BOOL_KEYS else data[key]
        return out

    assets_kwargs = pick(_ASSET_KEYS)
    if "gold_karat" in assets_kwargs:
        assets_kwargs["gold_karat"] = int(float(assets_kwargs["gold_karat"]))
    return ZakatInput(
        assets=Assets(**assets_kwargs),
        liabilities=Liabilities(**pick(_LIABILITY_KEYS)),
        rates=MetalRates(**pick(_RATE_KEYS)),
        nisab_basis=str(data.get("nisab_basis", "silver")),
        hawl_completed=_parse_bool("hawl_completed", data.get("hawl_completed", True)),
    )


def load_input_csv(path: str | Path) -> ZakatInput:
    data: dict[str, str] = {}
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None or "key" not in reader.fieldnames:
            raise ValueError("CSV must have 'key,value' columns")
        for row in reader:
            key = (row.get("key") or "").strip()
            if not key:
                continue
            if key in data:
                raise ValueError(f"duplicate key in CSV: {key}")
            data[key] = (row.get("value") or "").strip()
    return input_from_dict(data)


def load_input_json(path: str | Path) -> ZakatInput:
    with open(path, encoding="utf-8") as fh:
        return input_from_dict(json.load(fh))


def export_report(result: ZakatResult, path: str | Path) -> Path:
    """Write the calculation result as a JSON report; returns the path."""
    path = Path(path)
    path.write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")
    return path
