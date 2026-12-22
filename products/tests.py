from django.urls import reverse
from rest_framework.test import APITestCase

from accounts.models import User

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
