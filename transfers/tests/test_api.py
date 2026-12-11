
import pytest
from decimal import Decimal
from rest_framework.test import APIClient

from transfers.models import Customer, Recipient, Transfer


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def sample_data(db):
    customer = Customer.objects.create(
        name="John Doe",
        email="john@example.com"
    )

    another_customer = Customer.objects.create(
        name="Mary Smith",
        email="mary@example.com"
    )

    recipient = Recipient.objects.create(
        customer=customer,
        name="Jane Doe"
    )

    another_recipient = Recipient.objects.create(
        customer=another_customer,
        name="Peter Smith"
    )

    return {
        "customer": customer,
        "another_customer": another_customer,
        "recipient": recipient,
        "another_recipient": another_recipient,
    }


@pytest.mark.django_db
def test_health_endpoint(api_client):
    response = api_client.get("/api/health")

    assert response.status_code == 200
    assert response.data["status"] == "ok"


@pytest.mark.django_db
def test_create_transfer(api_client, sample_data):
    response = api_client.post(
        "/api/transfers",
        {
            "customerId": sample_data["customer"].id,
            "recipientId": sample_data["recipient"].id,
            "amount": "100.00",
        },
        format="json"
    )

    assert response.status_code == 201
    assert response.data["fee"] == "3.00"
    assert response.data["total"] == "103.00"
    assert response.data["status"] == "PENDING"


@pytest.mark.django_db
@pytest.mark.parametrize(
    "amount",
    ["5.00", "1001.00", "-10.00"]
)
def test_create_transfer_rejects_invalid_amount(
    api_client, sample_data, amount
):
    response = api_client.post(
        "/api/transfers",
        {
            "customerId": sample_data["customer"].id,
            "recipientId": sample_data["recipient"].id,
            "amount": amount,
        },
        format="json"
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_recipient_must_belong_to_customer(api_client, sample_data):
    response = api_client.post(
        "/api/transfers",
        {
            "customerId": sample_data["customer"].id,
            "recipientId": sample_data["another_recipient"].id,
            "amount": "100.00",
        },
        format="json"
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_retrieve_transfer(api_client, sample_data):
    transfer = Transfer.objects.create(
        customer=sample_data["customer"],
        recipient=sample_data["recipient"],
        amount=Decimal("100.00"),
        fee=Decimal("3.00"),
        total=Decimal("103.00"),
        status=Transfer.Status.PENDING
    )

    response = api_client.get(f"/api/transfers/{transfer.id}")

    assert response.status_code == 200
    assert response.data["id"] == transfer.id


@pytest.mark.django_db
def test_retrieve_nonexistent_transfer(api_client):
    response = api_client.get("/api/transfers/99999")

    assert response.status_code == 404


@pytest.mark.django_db
def test_cancel_pending_transfer(api_client, sample_data):
    transfer = Transfer.objects.create(
        customer=sample_data["customer"],
        recipient=sample_data["recipient"],
        amount=Decimal("100.00"),
        fee=Decimal("3.00"),
        total=Decimal("103.00"),
        status=Transfer.Status.PENDING
    )

    response = api_client.patch(
        f"/api/transfers/{transfer.id}/cancel"
    )

    assert response.status_code == 200

    transfer.refresh_from_db()

    assert transfer.status == Transfer.Status.CANCELLED


@pytest.mark.django_db
def test_cancel_already_cancelled_transfer(api_client, sample_data):
    transfer = Transfer.objects.create(
        customer=sample_data["customer"],
        recipient=sample_data["recipient"],
        amount=Decimal("100.00"),
        fee=Decimal("3.00"),
        total=Decimal("103.00"),
        status=Transfer.Status.CANCELLED
    )

    response = api_client.patch(
        f"/api/transfers/{transfer.id}/cancel"
    )

    assert response.status_code == 409


@pytest.mark.django_db
def test_customer_transfer_history(api_client, sample_data):
    customer = sample_data["customer"]
    recipient = sample_data["recipient"]

    first = Transfer.objects.create(
        customer=customer,
        recipient=recipient,
        amount=Decimal("100.00"),
        fee=Decimal("3.00"),
        total=Decimal("103.00"),
        status=Transfer.Status.PENDING
    )

    second = Transfer.objects.create(
        customer=customer,
        recipient=recipient,
        amount=Decimal("50.00"),
        fee=Decimal("2.00"),
        total=Decimal("52.00"),
        status=Transfer.Status.PAID
    )

    response = api_client.get(
        f"/api/customers/{customer.id}/transfers"
    )

    assert response.status_code == 200
    assert len(response.data) == 2
    assert response.data[0]["id"] == second.id
    assert response.data[1]["id"] == first.id


@pytest.mark.django_db
def test_customer_transfer_status_filter(api_client, sample_data):
    customer = sample_data["customer"]
    recipient = sample_data["recipient"]

    Transfer.objects.create(
        customer=customer,
        recipient=recipient,
        amount=Decimal("100.00"),
        fee=Decimal("3.00"),
        total=Decimal("103.00"),
        status=Transfer.Status.PENDING
    )

    Transfer.objects.create(
        customer=customer,
        recipient=recipient,
        amount=Decimal("50.00"),
        fee=Decimal("2.00"),
        total=Decimal("52.00"),
        status=Transfer.Status.PAID
    )

    response = api_client.get(
        f"/api/customers/{customer.id}/transfers?status=PENDING"
    )

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["status"] == "PENDING"
