from decimal import Decimal

from django.urls import reverse
from rest_framework.test import APITestCase

from accounts.models import User
from cart.models import Cart, CartItem
from products.models import Category, Product, ProductVariant

from .models import DiscountCode


class DiscountApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number="+989121234575",
            password="SaferPassword1!",
            first_name="Discount",
            last_name="Customer",
        )
        category = Category.objects.create(name="Discounts", slug="discounts")
        product = Product.objects.create(
            name="Rice",
            slug="rice-discount",
            category=category,
            rice_type=Product.RiceType.SADRI,
            origin="Gilan",
            brand="Farm",
        )
        variant = ProductVariant.objects.create(
            product=product,
            weight_kg=5,
            price="300.00",
            stock_quantity=5,
            sku="DISC-5",
        )
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, variant=variant, quantity=2)
        self.client.force_authenticate(user=self.user)

    def test_discount_preview_uses_server_calculated_cart_subtotal(self):
        DiscountCode.objects.create(
            code="FIXED",
            discount_type=DiscountCode.DiscountType.FIXED,
            value="50.00",
            minimum_order_amount="500.00",
        )
        response = self.client.post(
            reverse("discount-validate"),
            {"code": "fixed", "subtotal": "0.01"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["subtotal"], Decimal("600.00"))
        self.assertEqual(response.data["discount_amount"], Decimal("50.00"))
        self.assertEqual(response.data["total"], Decimal("550.00"))

    def test_customer_cannot_manage_discount_codes(self):
        response = self.client.post(
            reverse("discount-code-list"),
            {
                "code": "NOPE",
                "discount_type": "FIXED",
                "value": "10.00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 403)
