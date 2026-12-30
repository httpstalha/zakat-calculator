"""Payment planner: split zakat due into instalments that sum exactly.

Rounding remainder (in paisa) is spread one paisa at a time over the first
instalments, so the plan always totals the remaining amount exactly.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .calculator import DISCLAIMER
from .models import D, ZERO, money

# Commonly cited recipient categories (Qur'an 9:60), listed as a reminder
# only — who qualifies in a given case is a ruling for a scholar, not this tool.
SUGGESTED_CATEGORIES_NOTE = (
    "Zakat is given to the categories mentioned in Qur'an 9:60 (e.g. the poor "
    "and needy). This planner only schedules payments; confirm eligible "
    "recipients with a qualified scholar."
)


@dataclass
class PaymentPlan:
    total_due: Decimal
    already_paid: Decimal
    remaining: Decimal
    instalments: list[Decimal]
    progress_pct: float
    categories_note: str = SUGGESTED_CATEGORIES_NOTE
    disclaimer: str = DISCLAIMER

    def to_dict(self) -> dict:
        return {
            "total_due_pkr": float(self.total_due),
            "already_paid_pkr": float(self.already_paid),
            "remaining_pkr": float(self.remaining),
            "instalments_pkr": [float(i) for i in self.instalments],
            "instalment_count": len(self.instalments),
            "progress_pct": self.progress_pct,
            "categories_note": self.categories_note,
            "disclaimer": self.disclaimer,
        }


def plan_instalments(
    total_due: object, months: int = 12, already_paid: object = ZERO
) -> PaymentPlan:
    """Split ``total_due - already_paid`` into ``months`` equal instalments.

    Use months=1 for a single Ramadan payment, 12 for monthly payments.
    """
    due = money(total_due)
    paid = money(already_paid)
    if due < 0:
        raise ValueError("total_due must not be negative")
    if paid < 0:
        raise ValueError("already_paid must not be negative")
    if paid > due:
        raise ValueError("already_paid cannot exceed total_due")
    if int(months) != months or months < 1:
        raise ValueError("months must be a positive whole number")
    months = int(months)

    remaining = money(due - paid)
    total_paisa = int(remaining * 100)
    base, extra = divmod(total_paisa, months)
    instalments = [
        money(Decimal(base + (1 if i < extra else 0)) / 100) for i in range(months)
    ]
    progress = round(float(paid / due * 100), 2) if due > 0 else 100.0
    return PaymentPlan(
        total_due=due, already_paid=paid, remaining=remaining,
        instalments=instalments, progress_pct=progress,
    )
