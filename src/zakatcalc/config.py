"""Optional environment configuration (see .env.example)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Settings:
    project_name: str = "Zakat Calculator"
    default_nisab_basis: str = "silver"
    default_gold_rate_per_gram: Decimal = Decimal("24000")
    default_silver_rate_per_gram: Decimal = Decimal("320")


def load_settings() -> Settings:
    return Settings(
        project_name=os.getenv("ZAKATCALC_PROJECT_NAME", "Zakat Calculator"),
        default_nisab_basis=os.getenv("ZAKATCALC_NISAB_BASIS", "silver"),
        default_gold_rate_per_gram=Decimal(
            os.getenv("ZAKATCALC_GOLD_RATE_PER_GRAM", "24000")
        ),
        default_silver_rate_per_gram=Decimal(
            os.getenv("ZAKATCALC_SILVER_RATE_PER_GRAM", "320")
        ),
    )
