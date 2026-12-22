from decimal import Decimal

from django.db import transaction
from rest_framework.exceptions import NotFound, ValidationError

from products.models import ProductVariant

from .models import Cart, CartItem


def get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return (
        Cart.objects.filter(pk=cart.pk)
        .prefetch_related("items__variant__product")
        .get()
    )


def cart_subtotal(cart):
    return sum(
        (item.variant.price * item.quantity for item in cart.items.all()),
        Decimal("0.00"),
    )


@transaction.atomic
def add_item(user, variant_id, quantity):
    cart, _ = Cart.objects.select_for_update().get_or_create(user=user)
    try:
        variant = ProductVariant.objects.select_for_update().select_related("product").get(
            pk=variant_id,
            is_active=True,
            product__is_active=True,
        )
    except ProductVariant.DoesNotExist as exc:
        raise ValidationError({"variant_id": "This product variant is unavailable."}) from exc

    item = CartItem.objects.select_for_update().filter(
        cart=cart,
        variant=variant,
    ).first()
    new_quantity = quantity + (item.quantity if item else 0)
    if new_quantity > variant.stock_quantity:
        raise ValidationError({"quantity": "Requested quantity exceeds available stock."})

    if item:
        item.quantity = new_quantity
        item.save(update_fields=["quantity", "updated_at"])
    else:
        CartItem.objects.create(cart=cart, variant=variant, quantity=new_quantity)
    return get_cart(user)


@transaction.atomic
def update_item_quantity(user, item_id, quantity):
    cart = Cart.objects.select_for_update().filter(user=user).first()
    if cart is None:
        raise NotFound("Cart not found.")
    item = (
        CartItem.objects.select_for_update()
        .filter(pk=item_id, cart=cart)
        .first()
    )
    if item is None:
        raise NotFound("Cart item not found.")

    try:
        variant = ProductVariant.objects.select_for_update().select_related("product").get(
            pk=item.variant_id,
            is_active=True,
            product__is_active=True,
        )
    except ProductVariant.DoesNotExist as exc:
        raise ValidationError({"quantity": "This product variant is unavailable."}) from exc
    if quantity > variant.stock_quantity:
        raise ValidationError({"quantity": "Requested quantity exceeds available stock."})

    item.quantity = quantity
    item.save(update_fields=["quantity", "updated_at"])
    return get_cart(user)


@transaction.atomic
def remove_item(user, item_id):
    cart = Cart.objects.select_for_update().filter(user=user).first()
    if cart is None:
        raise NotFound("Cart not found.")
    deleted, _ = CartItem.objects.filter(pk=item_id, cart=cart).delete()
    if not deleted:
        raise NotFound("Cart item not found.")
