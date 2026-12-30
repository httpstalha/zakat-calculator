"""Zakat Calculator — nisab, monetary zakat, ushr, livestock and payment planning.

A calculation aid with configurable assumptions. It is not a fatwa; consult a
qualified scholar for personal rulings.
"""
from .calculator import ZakatInput, ZakatResult, calculate_zakat
from .models import Assets, Liabilities, MetalRates
from .nisab import nisab_value
from .planner import plan_instalments
from .ushr import calculate_ushr

__version__ = "0.1.0"
__all__ = [
    "Assets",
    "Liabilities",
    "MetalRates",
    "ZakatInput",
    "ZakatResult",
    "calculate_ushr",
    "calculate_zakat",
    "nisab_value",
    "plan_instalments",
]
