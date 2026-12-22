from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Count
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from orders.models import Order

from .models import DiscountCode


def calculate_discount(code, subtotal, lock=False):
    code = (code or "").strip().upper()
    if not code:
        return None, Decimal("0.00")

    queryset = DiscountCode.objects
    if lock:
        queryset = queryset.select_for_update()
    discount = queryset.filter(code=code, is_active=True).first()
    if discount is None:
        raise ValidationError({"discount_code": "This discount code is invalid or inactive."})

    now = timezone.now()
    if discount.starts_at and discount.starts_at > now:
        raise ValidationError({"discount_code": "This discount code is not active yet."})
    if discount.expires_at and discount.expires_at <= now:
        raise ValidationError({"discount_code": "This discount code has expired."})
    if subtotal < discount.minimum_order_amount:
        raise ValidationError(
            {"discount_code": "The order does not meet the minimum amount for this code."}
        )
    if discount.usage_limit is not None:
        used_count = (
            discount.redemptions.exclude(order__status=Order.Status.CANCELLED)
            .aggregate(count=Count("id"))["count"]
        )
        if used_count >= discount.usage_limit:
            raise ValidationError({"discount_code": "This discount code has reached its usage limit."})

    if discount.discount_type == DiscountCode.DiscountType.PERCENTAGE:
        if discount.value > 100:
            raise ValidationError({"discount_code": "Percentage discounts cannot exceed 100."})
        amount = (subtotal * discount.value / Decimal("100")).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
    else:
        amount = discount.value

    if discount.maximum_discount_amount is not None:
        amount = min(amount, discount.maximum_discount_amount)
    amount = min(amount, subtotal)
    return discount, amount
