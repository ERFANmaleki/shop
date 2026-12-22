from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["order", "amount", "status", "provider", "created_at", "paid_at"]
    list_filter = ["status", "provider"]
    search_fields = ["transaction_id", "order__order_number"]
    readonly_fields = [
        "order",
        "amount",
        "status",
        "provider",
        "transaction_id",
        "created_at",
        "paid_at",
    ]
