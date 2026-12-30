"""Livestock zakat — simplified, table-driven thresholds.

Covers sheep/goats and cattle kept for grazing/breeding (sa'imah) for a full
year. Animals kept for trade are instead valued as business inventory in the
monetary calculation. Simplified tables; confirm details with a scholar.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .calculator import DISCLAIMER


@dataclass
class LivestockResult:
    animal: str
    count: int
    eligible: bool
    due_description: str
    due_animals: dict[str, int]
    disclaimer: str = DISCLAIMER

    def to_dict(self) -> dict:
        return {
            "animal": self.animal,
            "count": self.count,
            "eligible": self.eligible,
            "due_description": self.due_description,
            "due_animals": self.due_animals,
            "disclaimer": self.disclaimer,
        }


def _validate(count: int) -> int:
    if int(count) != count or count < 0:
        raise ValueError("animal count must be a non-negative whole number")
    return int(count)


def sheep_goat_zakat(count: int) -> LivestockResult:
    """40-120: 1 sheep; 121-200: 2; 201-300: 3; above 300: 1 per 100."""
    count = _validate(count)
    if count < 40:
        due = 0
    elif count <= 120:
        due = 1
    elif count <= 200:
        due = 2
    elif count <= 300:
        due = 3
    else:
        due = math.ceil(count / 100)
    return LivestockResult(
        animal="sheep_goats",
        count=count,
        eligible=due > 0,
        due_description=(
            f"{due} sheep/goat(s) due on {count} sheep/goats."
            if due
            else f"No zakat due below 40 sheep/goats (have {count})."
        ),
        due_animals={"sheep_or_goat": due} if due else {},
    )


# (min, max, tabi' [1-year], musinnah [2-year]) — classical cattle table.
_CATTLE_TABLE = [
    (30, 39, 1, 0),
    (40, 59, 0, 1),
    (60, 69, 2, 0),
    (70, 79, 1, 1),
    (80, 89, 0, 2),
    (90, 99, 3, 0),
    (100, 109, 2, 1),
    (110, 119, 1, 2),
    (120, 120, 0, 3),  # or 4 tabi' — equivalent option, noted in description
]


def cattle_zakat(count: int) -> LivestockResult:
    """Every 30 cattle: a tabi' (1-year); every 40: a musinnah (2-year)."""
    count = _validate(count)
    if count < 30:
        return LivestockResult(
            animal="cattle", count=count, eligible=False,
            due_description=f"No zakat due below 30 cattle (have {count}).",
            due_animals={},
        )
    tabi = musinnah = None
    for lo, hi, t, m in _CATTLE_TABLE:
        if lo <= count <= hi:
            tabi, musinnah = t, m
            break
    if tabi is None:  # above 120: combine 30s and 40s to cover the herd
        best = None
        for m in range(0, count // 40 + 1):
            remainder = count - 40 * m
            t = remainder // 30
            covered = 40 * m + 30 * t
            # Maximise covered herd; on a tie prefer more musinnah (older animals).
            if covered <= count and (best is None or (covered, m) > (best[0], best[2])):
                best = (covered, t, m)
        _, tabi, musinnah = best
    parts = []
    if tabi:
        parts.append(f"{tabi} tabi' (1-year)")
    if musinnah:
        parts.append(f"{musinnah} musinnah (2-year)")
    note = " (or 4 tabi' instead)" if count == 120 else ""
    due_animals = {}
    if tabi:
        due_animals["tabi_1_year"] = tabi
    if musinnah:
        due_animals["musinnah_2_year"] = musinnah
    return LivestockResult(
        animal="cattle", count=count, eligible=True,
        due_description=f"{' + '.join(parts)} due on {count} cattle{note}.",
        due_animals=due_animals,
    )
