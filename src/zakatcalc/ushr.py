"""Ushr — zakat on agricultural produce, separate from monetary zakat.

Rain-fed land: 10% of produce. Irrigated land (paid watering): 5%.
Mixed: 7.5%. Due only at/above the threshold of 5 wasq (~653 kg,
configurable). Due at harvest; no hawl condition.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .calculator import DISCLAIMER
from .models import D, ZERO, money

USHR_RATES = {
    "rain_fed": Decimal("0.10"),
    "irrigated": Decimal("0.05"),
    "mixed": Decimal("0.075"),
}
DEFAULT_THRESHOLD_KG = Decimal("653")  # 5 wasq, commonly cited approximation


@dataclass
class UshrResult:
    produce_kg: Decimal
    irrigation: str
    rate: Decimal
    threshold_kg: Decimal
    eligible: bool
    ushr_kg: Decimal
    ushr_value_pkr: Decimal | None
    reason: str
    disclaimer: str = DISCLAIMER

    def to_dict(self) -> dict:
        return {
            "produce_kg": float(self.produce_kg),
            "irrigation": self.irrigation,
            "rate": float(self.rate),
            "threshold_kg": float(self.threshold_kg),
            "eligible": self.eligible,
            "ushr_kg": float(self.ushr_kg),
            "ushr_value_pkr": float(self.ushr_value_pkr)
            if self.ushr_value_pkr is not None
            else None,
            "reason": self.reason,
            "disclaimer": self.disclaimer,
        }


def calculate_ushr(
    produce_kg: object,
    irrigation: str = "rain_fed",
    price_per_kg: object | None = None,
    produce_value_pkr: object | None = None,
    threshold_kg: object = DEFAULT_THRESHOLD_KG,
) -> UshrResult:
    kg = D(produce_kg)
    if kg < 0:
        raise ValueError("produce_kg must not be negative")
    threshold = D(threshold_kg)
    if threshold <= 0:
        raise ValueError("threshold_kg must be greater than 0")
    irrigation = str(irrigation).lower()
    if irrigation not in USHR_RATES:
        raise ValueError(f"irrigation must be one of {tuple(USHR_RATES)} (got {irrigation!r})")
    if price_per_kg is not None and D(price_per_kg) < 0:
        raise ValueError("price_per_kg must not be negative")
    if produce_value_pkr is not None and D(produce_value_pkr) < 0:
        raise ValueError("produce_value_pkr must not be negative")

    rate = USHR_RATES[irrigation]
    if kg < threshold:
        return UshrResult(
            produce_kg=kg, irrigation=irrigation, rate=rate, threshold_kg=threshold,
            eligible=False, ushr_kg=Decimal("0"), ushr_value_pkr=ZERO,
            reason=(
                f"Produce {kg} kg is below the ushr threshold of {threshold} kg "
                "(5 wasq), so no ushr is due."
            ),
        )
    ushr_kg = (kg * rate).quantize(Decimal("0.001"))
    if produce_value_pkr is not None:
        value = money(D(produce_value_pkr) * rate)
    elif price_per_kg is not None:
        value = money(ushr_kg * D(price_per_kg))
    else:
        value = None
    return UshrResult(
        produce_kg=kg, irrigation=irrigation, rate=rate, threshold_kg=threshold,
        eligible=True, ushr_kg=ushr_kg, ushr_value_pkr=value,
        reason=(
            f"{irrigation.replace('_', '-')} produce at/above {threshold} kg: "
            f"ushr is {rate * 100}% = {ushr_kg} kg"
            + (f" (PKR {value:,.2f})." if value is not None else ".")
        ),
    )
