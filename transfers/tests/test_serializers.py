import pytest

from rest_framework.exceptions import ValidationError

from transfers.models import Customer, Recipient
from transfers.serializers import TransferCreateSerializer


@pytest.mark.django_db
def test_valid_transfer_request():
    customer = Customer.objects.create(
        name="John Doe",
        email="john@example.com"
    )

    recipient = Recipient.objects.create(
        customer=customer,
        name="Jane Doe"
    )

    data = {
        "customerId": customer.id,
        "recipientId": recipient.id,
        "amount": "100.00"
    }

    serializer = TransferCreateSerializer(data=data)

    assert serializer.is_valid(), serializer.errors


@pytest.mark.django_db
def test_recipient_must_belong_to_customer():
    customer1 = Customer.objects.create(
        name="John Doe",
        email="john@example.com"
    )

    customer2 = Customer.objects.create(
        name="Mary Doe",
        email="mary@example.com"
    )

    recipient = Recipient.objects.create(
        customer=customer2,
        name="Jane Doe"
    )

    data = {
        "customerId": customer1.id,
        "recipientId": recipient.id,
        "amount": "100.00"
    }

    serializer = TransferCreateSerializer(data=data)

    assert not serializer.is_valid()
    assert "recipientId" in serializer.errors


@pytest.mark.django_db
def test_transfer_amount_must_be_within_limits():
    customer = Customer.objects.create(
        name="John Doe",
        email="john@example.com"
    )

    recipient = Recipient.objects.create(
        customer=customer,
        name="Jane Doe"
    )

    data = {
        "customerId": customer.id,
        "recipientId": recipient.id,
        "amount": "5.00"
    }

    serializer = TransferCreateSerializer(data=data)

    assert not serializer.is_valid()
    assert "amount" in serializer.errors