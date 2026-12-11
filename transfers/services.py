
from decimal import Decimal, ROUND_HALF_UP


MINIMUM_FEE = Decimal("2.00")
FEE_RATE = Decimal("0.03")


def calculate_transfer_fee(amount: Decimal) -> Decimal:
    """
    Calculate the transfer fee.

    Fee is 3% of the transfer amount,
    subject to a minimum fee of USD 2.
    """

    amount = Decimal(str(amount))

    calculated_fee = amount * FEE_RATE

    fee = max(calculated_fee, MINIMUM_FEE)

    return fee.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def calculate_transfer_total(
    amount: Decimal,
    fee: Decimal
) -> Decimal:
    """Calculate the total amount payable."""

    return (amount + fee).quantize(Decimal("0.01"))



from django.db import transaction

from .models import Transfer
from .serializers import TransferCreateSerializer


@transaction.atomic
def create_transfer(validated_data):
    from .models import Customer, Recipient

    customer = Customer.objects.get(
        id=validated_data["customerId"]
    )

    recipient = Recipient.objects.get(
        id=validated_data["recipientId"],
        customer=customer
    )

    amount = validated_data["amount"]
    fee = calculate_transfer_fee(amount)
    total = calculate_transfer_total(amount, fee)

    transfer = Transfer.objects.create(
        customer=customer,
        recipient=recipient,
        amount=amount,
        fee=fee,
        total=total,
        status=Transfer.Status.PENDING
    )

    return transfer
