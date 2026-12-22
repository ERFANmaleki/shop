from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from accounts.models import User
from cart.models import Cart, CartItem
from orders.models import Order
from products.models import Category, Product, ProductVariant

from .models import Payment


class PaymentApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number="+989121234574",
            password="SaferPassword1!",
            first_name="Payment",
            last_name="Customer",
        )
        category = Category.objects.create(name="Payments", slug="payments")
        product = Product.objects.create(
            name="Rice",
            slug="rice-payment",
            category=category,
            rice_type=Product.RiceType.HASHEMI,
            origin="Gilan",
            brand="Farm",
        )
        variant = ProductVariant.objects.create(
            product=product,
            weight_kg=5,
            price="500.00",
            stock_quantity=5,
            sku="PAY-5",
        )
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, variant=variant, quantity=1)
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            reverse("order-create"),
            {
                "shipping_address": "12 Rice Street, Tehran",
                "phone_number": self.user.phone_number,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.order_id = response.data["id"]

    def test_payment_uses_order_amount_and_requires_server_verification(self):
        initiated = self.client.post(
            reverse("payment-initiate"),
            {
                "order_id": self.order_id,
                "amount": "0.01",
                "success": True,
            },
            format="json",
        )
        self.assertEqual(initiated.status_code, 201)
        self.assertEqual(initiated.data["amount"], "500.00")
        self.assertEqual(initiated.data["status"], Payment.Status.PENDING)
        self.assertEqual(Order.objects.get(pk=self.order_id).status, Order.Status.PENDING)

        payment_id = initiated.data["id"]
        verified = self.client.post(
            reverse("payment-verify", args=[payment_id]),
            {},
            format="json",
        )
        self.assertEqual(verified.status_code, 200)
        self.assertEqual(verified.data["status"], Payment.Status.SUCCEEDED)
        self.assertEqual(Order.objects.get(pk=self.order_id).status, Order.Status.PAID)

        duplicate = self.client.post(
            reverse("payment-verify", args=[payment_id]),
            {},
            format="json",
        )
        self.assertEqual(duplicate.status_code, 200)
        self.assertEqual(Payment.objects.filter(order_id=self.order_id).count(), 1)

    def test_payment_initiation_is_idempotent(self):
        url = reverse("payment-initiate")
        first = self.client.post(url, {"order_id": self.order_id}, format="json")
        second = self.client.post(url, {"order_id": self.order_id}, format="json")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.data["id"], second.data["id"])

    @override_settings(MOCK_PAYMENT_AUTO_APPROVE=False)
    def test_disabled_mock_gateway_does_not_mark_order_paid(self):
        initiated = self.client.post(
            reverse("payment-initiate"),
            {"order_id": self.order_id},
            format="json",
        )
        response = self.client.post(
            reverse("payment-verify", args=[initiated.data["id"]]),
            {},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["status"], Payment.Status.FAILED)
        self.assertEqual(
            Order.objects.get(pk=self.order_id).status,
            Order.Status.PENDING,
        )
