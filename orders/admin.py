from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = [
        "variant",
        "product_name",
        "weight_kg",
        "sku",
        "quantity",
        "unit_price",
    ]
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["order_number", "user", "status", "total", "created_at"]
    list_filter = ["status", "created_at"]
    search_fields = ["order_number", "user__phone_number", "phone_number"]
    readonly_fields = [
        "order_number",
        "user",
        "shipping_address",
        "phone_number",
        "subtotal",
        "discount_amount",
        "total",
        "discount_code",
        "created_at",
        "updated_at",
    ]
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ["order", "product_name", "weight_kg", "quantity", "unit_price"]
    list_select_related = ["order"]
