from decimal import Decimal

from django.db import transaction
from rest_framework.exceptions import NotFound, ValidationError

from cart.models import Cart, CartItem
from discounts.models import DiscountRedemption
from discounts.services import calculate_discount
from payments.models import Payment
from products.models import ProductVariant

from .models import Order, OrderItem


@transaction.atomic
def create_order(user, shipping_address, phone_number, discount_code=None):
    cart = Cart.objects.select_for_update().filter(user=user).first()
    if cart is None:
        raise ValidationError({"cart": "Your cart is empty."})

    cart_items = list(
        CartItem.objects.filter(cart=cart).order_by("variant_id")
    )
    if not cart_items:
        raise ValidationError({"cart": "Your cart is empty."})

    variants = {}
    for item in cart_items:
        variant = (
            ProductVariant.objects.select_for_update()
            .select_related("product")
            .get(pk=item.variant_id)
        )
        if not variant.is_active or not variant.product.is_active:
            raise ValidationError({"cart": "A product in your cart is no longer available."})
        if item.quantity > variant.stock_quantity:
            raise ValidationError(
                {"cart": f"Not enough stock for {variant.product.name} ({variant.weight_kg} kg)."}
            )
        variants[variant.pk] = variant

    subtotal = sum(
        (
            variants[item.variant_id].price * item.quantity
            for item in cart_items
        ),
        Decimal("0.00"),
    )
    discount, discount_amount = calculate_discount(
        discount_code,
        subtotal,
        lock=True,
    )
    order = Order.objects.create(
        user=user,
        shipping_address=shipping_address,
        phone_number=phone_number,
        subtotal=subtotal,
        discount_amount=discount_amount,
        total=subtotal - discount_amount,
        discount_code=discount,
    )

    for item in cart_items:
        variant = variants[item.variant_id]
        OrderItem.objects.create(
            order=order,
            variant=variant,
            product_name=variant.product.name,
            weight_kg=variant.weight_kg,
            sku=variant.sku,
            quantity=item.quantity,
            unit_price=variant.price,
        )
        variant.stock_quantity -= item.quantity
        variant.save(update_fields=["stock_quantity"])

    if discount is not None:
        DiscountRedemption.objects.create(
            discount=discount,
            order=order,
            user=user,
        )
    CartItem.objects.filter(cart=cart).delete()
    return order


@transaction.atomic
def cancel_order(user, order_id):
    order = (
        Order.objects.select_for_update()
        .filter(pk=order_id, user=user)
        .first()
    )
    if order is None:
        raise NotFound("Order not found.")
    if order.status != Order.Status.PENDING:
        raise ValidationError({"status": "Only pending orders can be cancelled."})

    payment = Payment.objects.select_for_update().filter(order=order).first()
    if payment and payment.status == Payment.Status.SUCCEEDED:
        raise ValidationError({"status": "A paid order cannot be cancelled."})
    if payment and payment.status == Payment.Status.PENDING:
        payment.status = Payment.Status.FAILED
        payment.save(update_fields=["status"])

    items = order.items.exclude(variant__isnull=True).order_by("variant_id")
    for item in items:
        variant = ProductVariant.objects.select_for_update().get(pk=item.variant_id)
        variant.stock_quantity += item.quantity
        variant.save(update_fields=["stock_quantity"])

    order.status = Order.Status.CANCELLED
    order.save(update_fields=["status", "updated_at"])
    return order


@transaction.atomic
def update_order_status(order_id, status):
    order = Order.objects.select_for_update().filter(pk=order_id).first()
    if order is None:
        raise NotFound("Order not found.")
    allowed_transitions = {
        Order.Status.PAID: {Order.Status.PROCESSING},
        Order.Status.PROCESSING: {Order.Status.SHIPPED},
        Order.Status.SHIPPED: {Order.Status.DELIVERED},
    }
    if status not in allowed_transitions.get(order.status, set()):
        raise ValidationError(
            {"status": f"Cannot transition an order from {order.status} to {status}."}
        )
    order.status = status
    order.save(update_fields=["status", "updated_at"])
    return order
