from rest_framework import serializers

from .models import DiscountCode


class DiscountCodeSerializer(serializers.ModelSerializer):
    code = serializers.CharField(max_length=40)

    class Meta:
        model = DiscountCode
        fields = [
            "id",
            "code",
            "discount_type",
            "value",
            "starts_at",
            "expires_at",
            "minimum_order_amount",
            "maximum_discount_amount",
            "usage_limit",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_code(self, value):
        code = value.strip().upper()
        queryset = DiscountCode.objects.filter(code=code)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError("A discount code with this value already exists.")
        return code

    def validate(self, attrs):
        discount_type = attrs.get(
            "discount_type",
            getattr(self.instance, "discount_type", None),
        )
        value = attrs.get("value", getattr(self.instance, "value", None))
        if discount_type == DiscountCode.DiscountType.PERCENTAGE and value is not None and value > 100:
            raise serializers.ValidationError(
                {"value": "Percentage discounts cannot exceed 100."}
            )
        starts_at = attrs.get("starts_at", getattr(self.instance, "starts_at", None))
        expires_at = attrs.get("expires_at", getattr(self.instance, "expires_at", None))
        if starts_at and expires_at and expires_at <= starts_at:
            raise serializers.ValidationError(
                {"expires_at": "Expiration must be later than the start time."}
            )
        return attrs


class ValidateDiscountSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=40)


class DiscountPreviewSerializer(serializers.Serializer):
    code = serializers.CharField()
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    total = serializers.DecimalField(max_digits=12, decimal_places=2)
