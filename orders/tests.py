from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from cart.models import Cart, CartItem
from discounts.models import DiscountCode
from products.models import Category, Product, ProductVariant

from .models import Order, OrderItem


class OrderApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number="+989121234573",
            password="SaferPassword1!",
            first_name="Order",
            last_name="Customer",
        )
        category = Category.objects.create(name="Local", slug="local")
        self.product = Product.objects.create(
            name="Tarom Rice",
            slug="tarom-rice-order",
            category=category,
            rice_type=Product.RiceType.TAROM,
            origin="Mazandaran",
            brand="Farm",
        )
        self.variant = ProductVariant.objects.create(
            product=self.product,
            weight_kg=10,
            price="1000.00",
            stock_quantity=8,
            sku="TAR-10",
        )
        self.cart, _ = Cart.objects.get_or_create(user=self.user)
        self.client.force_authenticate(user=self.user)

    def add_cart_item(self, quantity=2):
        CartItem.objects.update_or_create(
            cart=self.cart,
            variant=self.variant,
            defaults={"quantity": quantity},
        )

    def create_order(self, discount_code=None):
        payload = {
            "shipping_address": "12 Rice Street, Tehran",
            "phone_number": self.user.phone_number,
        }
        if discount_code is not None:
            payload["discount_code"] = discount_code
        return self.client.post(reverse("order-create"), payload, format="json")

    def test_create_order_snapshots_price_and_reserves_stock(self):
        self.add_cart_item()
        response = self.create_order()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["subtotal"], "2000.00")
        self.assertEqual(response.data["total"], "2000.00")
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 6)
        self.assertFalse(CartItem.objects.filter(cart=self.cart).exists())

        self.variant.price = Decimal("1400.00")
        self.variant.save(update_fields=["price"])
        item = OrderItem.objects.get(order_id=response.data["id"])
        self.assertEqual(item.unit_price, Decimal("1000.00"))
        self.assertEqual(item.product_name, "Tarom Rice")

    def test_order_rejects_stock_that_changed_after_adding_to_cart(self):
        self.add_cart_item(quantity=2)
        self.variant.stock_quantity = 1
        self.variant.save(update_fields=["stock_quantity"])

        response = self.create_order()
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.filter(user=self.user).exists())
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 1)

    def test_cancel_pending_order_restores_stock(self):
        self.add_cart_item(quantity=2)
        created = self.create_order()
        order_id = created.data["id"]
        cancelled = self.client.post(
            reverse("order-cancel", args=[order_id]),
            {},
            format="json",
        )
        self.assertEqual(cancelled.status_code, 200)
        self.assertEqual(cancelled.data["status"], Order.Status.CANCELLED)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 8)

    def test_discount_is_validated_and_usage_limit_is_enforced(self):
        discount = DiscountCode.objects.create(
            code="SAVE10",
            discount_type=DiscountCode.DiscountType.PERCENTAGE,
            value=10,
            usage_limit=1,
        )
        self.add_cart_item(quantity=1)
        response = self.create_order("save10")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["discount_amount"], "100.00")
        self.assertEqual(response.data["total"], "900.00")

        self.add_cart_item(quantity=1)
        rejected = self.create_order("SAVE10")
        self.assertEqual(rejected.status_code, 400)
        self.assertEqual(discount.redemptions.count(), 1)

    def test_expired_discount_is_rejected(self):
        DiscountCode.objects.create(
            code="OLD",
            discount_type=DiscountCode.DiscountType.FIXED,
            value=100,
            expires_at=timezone.now() - timedelta(days=1),
        )
        self.add_cart_item(quantity=1)
        response = self.create_order("OLD")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.filter(user=self.user).exists())
