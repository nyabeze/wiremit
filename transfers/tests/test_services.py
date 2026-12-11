
from decimal import Decimal

import pytest

from transfers.services import (
    calculate_transfer_fee,
    calculate_transfer_total,
)


@pytest.mark.parametrize(
    "amount, expected_fee",
    [
        (Decimal("10.00"), Decimal("2.00")),
        (Decimal("50.00"), Decimal("2.00")),
        (Decimal("66.67"), Decimal("2.00")),
        (Decimal("100.00"), Decimal("3.00")),
        (Decimal("1000.00"), Decimal("30.00")),
    ],
)
def test_calculate_transfer_fee(amount, expected_fee):
    assert calculate_transfer_fee(amount) == expected_fee


def test_calculate_transfer_total():
    amount = Decimal("100.00")
    fee = calculate_transfer_fee(amount)

    assert calculate_transfer_total(amount, fee) == Decimal("103.00")
