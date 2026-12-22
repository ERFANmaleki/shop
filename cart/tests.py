from decimal import Decimal

from django.urls import reverse
from rest_framework.test import APITestCase

from accounts.models import User
from products.models import Category, Product, ProductVariant


class CartApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number="+989121234572",
            password="SaferPassword1!",
            first_name="Cart",
            last_name="Customer",
        )
        category = Category.objects.create(name="Rice", slug="rice")
        product = Product.objects.create(
            name="Sadri Rice",
            slug="sadri-rice",
            category=category,
            rice_type=Product.RiceType.SADRI,
            origin="Gilan",
            brand="Farm",
        )
        self.variant = ProductVariant.objects.create(
            product=product,
            weight_kg=5,
            price="100.00",
            stock_quantity=4,
            sku="SAD-5",
        )
        self.client.force_authenticate(user=self.user)

    def test_add_and_update_quantity_uses_backend_price_and_stock(self):
        response = self.client.post(
            reverse("cart-items"),
            {"variant_id": self.variant.pk, "quantity": 2, "price": "0.01"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["subtotal"], Decimal("200.00"))
        self.assertEqual(response.data["items"][0]["unit_price"], "100.00")

        item_id = response.data["items"][0]["id"]
        updated = self.client.patch(
            reverse("cart-item-detail", args=[item_id]),
            {"quantity": 3},
            format="json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["subtotal"], Decimal("300.00"))

        rejected = self.client.patch(
            reverse("cart-item-detail", args=[item_id]),
            {"quantity": 5},
            format="json",
        )
        self.assertEqual(rejected.status_code, 400)
