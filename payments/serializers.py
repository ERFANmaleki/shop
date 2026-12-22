from rest_framework import serializers

from .models import Payment


class InitiatePaymentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField(min_value=1)


class PaymentSerializer(serializers.ModelSerializer):
    order_number = serializers.UUIDField(source="order.order_number", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "order",
            "order_number",
            "amount",
            "status",
            "provider",
            "transaction_id",
            "created_at",
            "paid_at",
        ]
        read_only_fields = fields
