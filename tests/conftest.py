from decimal import Decimal

import pytest

from zakatcalc.calculator import ZakatInput
from zakatcalc.models import Assets, Liabilities, MetalRates

# Silver nisab = 612.36 * 320 = 195,955.20 ; gold nisab = 87.48 * 24,000 = 2,099,520
RATES = MetalRates(Decimal("24000"), Decimal("320"))


@pytest.fixture
def rates() -> MetalRates:
    return RATES


def make_input(assets=None, liabilities=None, basis="silver", hawl=True, rates=RATES):
    return ZakatInput(
        assets=assets or Assets(),
        liabilities=liabilities or Liabilities(),
        rates=rates,
        nisab_basis=basis,
        hawl_completed=hawl,
    )
