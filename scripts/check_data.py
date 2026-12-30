"""Validate the sample CSV files parse and produce sensible results."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from zakatcalc.calculator import calculate_zakat  # noqa: E402
from zakatcalc.dataio import load_input_csv  # noqa: E402


def main() -> int:
    data_dir = Path(__file__).resolve().parents[1] / "data"
    for path in sorted(data_dir.glob("*.csv")):
        result = calculate_zakat(load_input_csv(path))
        print(f"{path.name}: net PKR {result.net_wealth:,.2f}, "
              f"nisab PKR {result.nisab_pkr:,.2f}, due PKR {result.zakat_due:,.2f}")
        assert result.eligible and result.zakat_due > 0, path
    print("Sample data OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
