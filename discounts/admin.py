from django.contrib import admin

from .models import DiscountCode, DiscountRedemption


@admin.register(DiscountCode)
class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = [
        "code",
        "discount_type",
        "value",
        "is_active",
        "expires_at",
        "usage_limit",
    ]
    list_filter = ["discount_type", "is_active"]
    search_fields = ["code"]


@admin.register(DiscountRedemption)
class DiscountRedemptionAdmin(admin.ModelAdmin):
    list_display = ["discount", "order", "user", "redeemed_at"]
    list_select_related = ["discount", "order", "user"]
    search_fields = ["discount__code", "order__order_number", "user__phone_number"]
