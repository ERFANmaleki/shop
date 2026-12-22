from io import StringIO

from django.core.management import call_command
from django.urls import reverse
from rest_framework.test import APITestCase
from django.test import TestCase

from accounts.models import User

from cart.models import Cart, CartItem
from discounts.models import DiscountCode, DiscountRedemption
from orders.models import Order, OrderItem
from payments.models import Payment

from .models import Category, Product, ProductVariant


class ProductApiTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Premium", slug="premium")
        self.product = Product.objects.create(
            name="Hashemi Rice",
            slug="hashemi-rice",
            category=self.category,
            rice_type=Product.RiceType.HASHEMI,
            origin="Gilan",
            brand="Farm",
        )
        self.variant = ProductVariant.objects.create(
            product=self.product,
            weight_kg=5,
            price="750.00",
            stock_quantity=12,
            sku="HAS-5",
        )
        self.customer = User.objects.create_user(
            phone_number="+989121234570",
            password="SaferPassword1!",
            first_name="Test",
            last_name="Customer",
        )
        self.admin = User.objects.create_user(
            phone_number="+989121234571",
            password="SaferPassword1!",
            first_name="Test",
            last_name="Admin",
            role=User.Role.ADMIN,
            is_staff=True,
        )

    def test_public_listing_supports_filters_and_price_ordering(self):
        response = self.client.get(
            reverse("product-list"),
            {"rice_type": "HASHEMI", "weight_kg": 5, "min_price": 700},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["price"], "750.00")

    def test_price_range_must_match_a_single_variant(self):
        other = Product.objects.create(
            name="Other Hashemi",
            slug="other-hashemi",
            category=self.category,
            rice_type=Product.RiceType.HASHEMI,
            origin="Gilan",
            brand="Farm",
        )
        ProductVariant.objects.create(
            product=other,
            weight_kg=10,
            price="600.00",
            stock_quantity=5,
            sku="HAS-10-LOW",
        )
        ProductVariant.objects.create(
            product=other,
            weight_kg=20,
            price="900.00",
            stock_quantity=5,
            sku="HAS-20-HIGH",
        )
        response = self.client.get(
            reverse("product-list"),
            {"min_price": 800, "max_price": 850},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"], [])

    def test_only_admin_can_create_products(self):
        payload = {
            "name": "Tarom Rice",
            "slug": "tarom-rice",
            "category": self.category.pk,
            "rice_type": Product.RiceType.TAROM,
            "origin": "Mazandaran",
            "brand": "Farm",
        }
        self.client.force_authenticate(user=self.customer)
        denied = self.client.post(reverse("product-list"), payload, format="json")
        self.assertEqual(denied.status_code, 403)

        self.client.force_authenticate(user=self.admin)
        allowed = self.client.post(reverse("product-list"), payload, format="json")
        self.assertEqual(allowed.status_code, 201)
        self.assertTrue(Product.objects.filter(slug="tarom-rice").exists())


class SeedDataCommandTests(TestCase):
    def setUp(self):
        self.original_user = User.objects.create_user(
            phone_number="+989121234599",
            password="OriginalPassword1!",
            first_name="Original",
            last_name="Customer",
            email="original@example.com",
        )
        self.original_category = Category.objects.create(
            name="Existing category",
            slug="existing-category",
        )
        self.original_product = Product.objects.create(
            name="Existing rice",
            slug="existing-rice",
            category=self.original_category,
            rice_type=Product.RiceType.HASHEMI,
            origin="Existing origin",
            brand="Existing brand",
        )
        ProductVariant.objects.create(
            product=self.original_product,
            weight_kg=5,
            price="5000000",
            stock_quantity=10,
            sku="EXISTING-5KG",
        )

    def run_seed(self, *args):
        call_command(
            "seed_data",
            "--users=3",
            "--products=5",
            "--orders=6",
            "--discounts=2",
            "--seed=42",
            *args,
            stdout=StringIO(),
        )

    def test_seed_is_repeatable_and_creates_related_records(self):
        self.run_seed()
        self.run_seed()

        self.assertEqual(
            User.objects.filter(email__startswith="seed-data-user-").count(),
            3,
        )
        self.assertEqual(
            Category.objects.filter(slug__startswith="seed-category-").count(),
            4,
        )
        self.assertEqual(
            Product.objects.filter(slug__startswith="seed-rice-").count(),
            5,
        )
        self.assertEqual(
            ProductVariant.objects.filter(sku__startswith="SEED-RICE-").count(),
            15,
        )
        self.assertEqual(
            Order.objects.filter(user__email__startswith="seed-data-user-").count(),
            6,
        )
        self.assertEqual(
            Payment.objects.filter(
                order__user__email__startswith="seed-data-user-"
            ).count(),
            6,
        )
        self.assertGreater(
            OrderItem.objects.filter(
                order__user__email__startswith="seed-data-user-"
            ).count(),
            0,
        )
        self.assertGreater(
            DiscountRedemption.objects.filter(
                user__email__startswith="seed-data-user-"
            ).count(),
            0,
        )
        self.assertGreater(
            CartItem.objects.filter(
                cart__user__email__startswith="seed-data-user-"
            ).count(),
            0,
        )

        seeded_user = User.objects.get(phone_number="+9990000000001")
        self.assertTrue(seeded_user.check_password("RiceDemo123!"))
        self.assertTrue(seeded_user.email.endswith("@example.invalid"))
        self.assertEqual(
            set(Order.objects.filter(
                user__email__startswith="seed-data-user-"
            ).values_list("status", flat=True)),
            set(Order.Status.values),
        )
        for payment in Payment.objects.filter(
            order__user__email__startswith="seed-data-user-"
        ):
            self.assertEqual(payment.amount, payment.order.total)

    def test_clear_only_removes_seed_records(self):
        self.run_seed()
        self.run_seed("--clear")

        self.assertFalse(User.objects.filter(email__startswith="seed-data-user-").exists())
        self.assertFalse(Product.objects.filter(slug__startswith="seed-rice-").exists())
        self.assertFalse(Category.objects.filter(slug__startswith="seed-category-").exists())
        self.assertFalse(DiscountCode.objects.filter(code__startswith="SEED-RICE-").exists())
        self.assertFalse(Order.objects.filter(
            user__email__startswith="seed-data-user-"
        ).exists())
        self.assertTrue(User.objects.filter(pk=self.original_user.pk).exists())
        self.assertTrue(Product.objects.filter(pk=self.original_product.pk).exists())

    def test_clear_preserves_seed_product_used_by_non_seed_cart(self):
        self.run_seed()
        seeded_variant = ProductVariant.objects.get(sku="SEED-RICE-0001-5KG")
        cart = Cart.objects.create(user=self.original_user)
        CartItem.objects.create(cart=cart, variant=seeded_variant, quantity=1)

        call_command("seed_data", "--clear", stdout=StringIO())

        self.assertTrue(Product.objects.filter(pk=seeded_variant.product_id).exists())
        self.assertTrue(CartItem.objects.filter(cart=cart, variant=seeded_variant).exists())
        self.assertFalse(User.objects.filter(email__startswith="seed-data-user-").exists())

