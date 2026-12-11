
from rest_framework import serializers

from .models import Customer, Recipient, Transfer


class TransferCreateSerializer(serializers.Serializer):
    customerId = serializers.IntegerField()
    recipientId = serializers.IntegerField()
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    def validate_customerId(self, value):
        if not Customer.objects.filter(id=value).exists():
            raise serializers.ValidationError(
                "Customer does not exist."
            )
        return value

    def validate_recipientId(self, value):
        if not Recipient.objects.filter(id=value).exists():
            raise serializers.ValidationError(
                "Recipient does not exist."
            )
        return value

    def validate_amount(self, value):
        if value < 10 or value > 1000:
            raise serializers.ValidationError(
                "Transfer amount must be between USD 10 and USD 1000."
            )
        return value

    def validate(self, attrs):
        customer_id = attrs["customerId"]
        recipient_id = attrs["recipientId"]

        recipient_belongs_to_customer = Recipient.objects.filter(
            id=recipient_id,
            customer_id=customer_id
        ).exists()

        if not recipient_belongs_to_customer:
            raise serializers.ValidationError({
                "recipientId": (
                    "This recipient does not belong to the specified customer."
                )
            })

        return attrs


class TransferSerializer(serializers.ModelSerializer):

    customerId = serializers.IntegerField(source="customer_id")
    recipientId = serializers.IntegerField(source="recipient_id")

    class Meta:
        model = Transfer
        fields = [
            "id",
            "customerId",
            "recipientId",
            "amount",
            "fee",
            "total",
            "status",
            "created_at",
        ]
        read_only_fields = fields
