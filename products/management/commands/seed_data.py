import random
import uuid
from decimal import Decimal, ROUND_HALF_UP

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import User
from cart.models import Cart, CartItem
from discounts.models import DiscountCode, DiscountRedemption
from orders.models import Order, OrderItem
from payments.models import Payment
from products.models import Category, Product, ProductVariant


USER_EMAIL_PREFIX = "seed-data-user-"
USER_PHONE_PREFIX = "+999"
CATEGORY_SLUG_PREFIX = "seed-category-"
PRODUCT_SLUG_PREFIX = "seed-rice-"
DISCOUNT_CODE_PREFIX = "SEED-RICE-"
ORDER_NAMESPACE = uuid.UUID("c4b42390-652b-421c-b3a5-f32b76e156cb")

FIRST_NAMES = [
    "آرمان", "بهار", "پارسا", "ترانه", "داریوش", "رها", "سامان", "نیلوفر",
    "پیمان", "مهسا", "کیان", "هستی", "شایان", "نگار", "یاسمن", "مانی",
]
LAST_NAMES = [
    "نمونه‌پور", "آزمایشی", "داده‌ساز", "شبیه‌ساز", "تست‌وند", "فرضی",
    "داده‌نما", "آزمایشگر",
]
FAKE_CITIES = [
    "رشت", "ساری", "آمل", "گرگان", "قزوین", "تهران", "کرج", "لاهیجان",
]

CATEGORIES = [
    ("premium", "برنج ممتاز آزمایشی", "نمونه‌های مجازی برنج‌های ممتاز"),
    ("daily", "برنج روزمره آزمایشی", "نمونه‌های مجازی برای مصرف روزانه"),
    ("local", "برنج محلی آزمایشی", "نمونه‌های مجازی برنج‌های محلی"),
    ("organic", "برنج طبیعی آزمایشی", "نمونه‌های مجازی کشت طبیعی"),
]

RICE_PROFILES = [
    {
        "type": Product.RiceType.HASHEMI,
        "names": ["هاشمی", "هاشمی دانه‌بلند", "هاشمی معطر"],
        "brands": ["شالیزار نمونه", "دانه‌چین آزمایشی", "کشتزار مجازی"],
        "origins": ["گیلان، نمونه", "فومن، آزمایشی", "آستانه، داده نمایشی"],
        "category": "premium",
        "base_price": (5_200_000, 9_600_000),
        "description": "برنج هاشمی ایرانی با عطر دلپذیر و پخت مناسب؛ این رکورد صرفاً داده آزمایشی است.",
    },
    {
        "type": Product.RiceType.TAROM,
        "names": ["طارم", "طارم معطر", "طارم هاشمی"],
        "brands": ["خوش‌دانه نمونه", "برنج‌زار آزمایشی", "دانه‌طلایی مجازی"],
        "origins": ["مازندران، نمونه", "ساری، آزمایشی", "طارم، داده نمایشی"],
        "category": "premium",
        "base_price": (5_500_000, 10_200_000),
        "description": "نمونه نمایشی برنج طارم با دانه‌های خوش‌پخت؛ برند و قیمت برای تست سامانه ساخته شده‌اند.",
    },
    {
        "type": Product.RiceType.SADRI,
        "names": ["صدری", "صدری معطر", "صدری دانه‌بلند"],
        "brands": ["خوش‌عطر نمونه", "مزرعه آزمایشی", "برنج‌خانه مجازی"],
        "origins": ["تالش، نمونه", "صومعه‌سرا، آزمایشی", "گیلان، داده نمایشی"],
        "category": "local",
        "base_price": (5_000_000, 9_200_000),
        "description": "نمونه آزمایشی برنج صدری با دانه بلند و عطر طبیعی؛ مشخصات آن واقعی تجاری نیست.",
    },
    {
        "type": Product.RiceType.GHAJAR,
        "names": ["قجر", "قجر محلی", "قجر خوش‌پخت"],
        "brands": ["کشت سبز نمونه", "محصول آزمایشی شمال", "داده‌دانه مجازی"],
        "origins": ["گیلان، نمونه", "مازندران، آزمایشی", "شمال، داده نمایشی"],
        "category": "daily",
        "base_price": (4_200_000, 7_800_000),
        "description": "برنج قجر در بسته‌بندی نمایشی؛ این توضیح و قیمت برای آزمایش فروشگاه تولید شده است.",
    },
    {
        "type": Product.RiceType.OTHER,
        "names": ["شیرودی", "فجر", "نیم‌دانه ایرانی"],
        "brands": ["سفره نمونه", "محصول مجازی شمال", "دانه‌ساز آزمایشی"],
        "origins": ["مازندران، نمونه", "گلستان، آزمایشی", "ایران، داده نمایشی"],
        "category": "daily",
        "base_price": (3_800_000, 7_200_000),
        "description": "محصول برنج ایرانی مجازی با قیمت و جزئیات ساختگی برای تست عملکرد فروشگاه.",
    },
]

ORDER_STATUSES = [
    Order.Status.PENDING,
    Order.Status.PAID,
    Order.Status.PROCESSING,
    Order.Status.SHIPPED,
    Order.Status.DELIVERED,
    Order.Status.CANCELLED,
]


class Command(BaseCommand):
    help = "Create or clear clearly marked realistic rice-store test data."

    def add_arguments(self, parser):
        parser.add_argument("--users", type=int, default=10, help="Number of test customers (default: 10).")
        parser.add_argument("--products", type=int, default=18, help="Number of test rice products (default: 18).")
        parser.add_argument("--orders", type=int, default=12, help="Number of test orders (default: 12).")
        parser.add_argument("--discounts", type=int, default=4, help="Number of test discount codes (default: 4).")
        parser.add_argument("--seed", type=int, default=20261222, help="Random seed for repeatable test data.")
        parser.add_argument("--password", default="RiceDemo123!", help="Password assigned via Django's password hasher.")
        parser.add_argument("--clear", action="store_true", help="Delete only records marked as seed data.")

    @transaction.atomic
    def handle(self, *args, **options):
        if not options["clear"]:
            for key in ("users", "products", "orders", "discounts"):
                if options[key] < 0:
                    raise CommandError(f"--{key} cannot be negative.")
            if options["users"] == 0:
                raise CommandError("--users must be at least 1.")
            if options["products"] == 0:
                raise CommandError("--products must be at least 1.")
            if options["orders"] and options["users"] == 0:
                raise CommandError("At least one test user is required for orders.")
            if not options["password"]:
                raise CommandError("--password cannot be empty.")

        cleared = self.clear_seed_data()
        if options["clear"]:
            self.stdout.write(self.style.SUCCESS(self.format_counts("Removed seed records", cleared)))
            return

        preserved = sum(
            cleared.get(key, 0)
            for key in (
                "preserved_products",
                "preserved_categories",
                "preserved_discounts",
                "preserved_users",
            )
        )
        if preserved:
            raise CommandError(
                "Some existing seed records are referenced by non-seed data and were "
                "preserved. Seeding stopped to avoid changing that data. Use --clear "
                "to remove only unreferenced seed records, then retry."
            )

        rng = random.Random(options["seed"])
        categories = self.create_categories()
        users = self.create_users(options["users"], options["password"], rng)
        products, variants, initial_stock = self.create_products(
            options["products"],
            categories,
            options["orders"],
            rng,
        )
        discounts = self.create_discounts(options["discounts"], options["orders"], rng)
        self.create_carts(users, variants, rng)
        reserved_stock = self.create_orders(
            options["orders"],
            users,
            products,
            variants,
            discounts,
            rng,
        )
        self.apply_reserved_stock(initial_stock, reserved_stock)

        counts = {
            "users": len(users),
            "categories": len(categories),
            "products": len(products),
            "variants": len(variants),
            "cart_items": CartItem.objects.filter(
                cart__user__email__startswith=USER_EMAIL_PREFIX
            ).count(),
            "orders": Order.objects.filter(
                user__email__startswith=USER_EMAIL_PREFIX
            ).count(),
            "payments": Payment.objects.filter(
                order__user__email__startswith=USER_EMAIL_PREFIX
            ).count(),
            "discounts": len(discounts),
        }
        self.stdout.write(self.style.SUCCESS(self.format_counts("Seed data ready", counts)))
        self.stdout.write(
            f"Test customers can sign in with the supplied --password "
            f"(default: {options['password']}). All email addresses use example.invalid."
        )

    def create_categories(self):
        result = {}
        for key, name, description in CATEGORIES:
            slug = f"{CATEGORY_SLUG_PREFIX}{key}"
            existing = Category.objects.filter(slug=slug).first()
            if existing and existing.name != name:
                raise CommandError(
                    f"Refusing to overwrite category {slug!r} because it is not "
                    "marked as seed data."
                )
            category, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "description": description,
                    "is_active": True,
                },
            )
            result[key] = category
        return result

    def create_users(self, count, password, rng):
        result = []
        for index in range(1, count + 1):
            phone_number = f"{USER_PHONE_PREFIX}{index:010d}"
            email = f"{USER_EMAIL_PREFIX}{index:04d}@example.invalid"
            user = User.objects.filter(phone_number=phone_number).first()
            if user and user.email != email:
                raise CommandError(
                    f"Refusing to overwrite an existing non-seed user with "
                    f"phone number {phone_number}."
                )
            if user is None:
                user = User(
                    phone_number=phone_number,
                    email=email,
                    first_name=rng.choice(FIRST_NAMES),
                    last_name=rng.choice(LAST_NAMES),
                    role=User.Role.CUSTOMER,
                    is_active=True,
                )
            else:
                user.email = email
                user.first_name = rng.choice(FIRST_NAMES)
                user.last_name = rng.choice(LAST_NAMES)
                user.role = User.Role.CUSTOMER
                user.is_active = True
            user.set_password(password)
            user.save()
            result.append(user)
        return result

    def create_products(self, count, categories, order_count, rng):
        products = []
        variants = []
        initial_stock = {}
        stock_per_variant = max(120, order_count * 3 + 30)

        for index in range(1, count + 1):
            profile = rng.choice(RICE_PROFILES)
            name_part = rng.choice(profile["names"])
            brand = rng.choice(profile["brands"])
            slug = f"{PRODUCT_SLUG_PREFIX}{index:04d}"
            existing = Product.objects.filter(slug=slug).first()
            if existing and not existing.name.startswith("[نمونه آزمایشی]"):
                raise CommandError(
                    f"Refusing to overwrite product {slug!r} because it is not "
                    "marked as seed data."
                )
            product, _ = Product.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": f"[نمونه آزمایشی] برنج {name_part} {index:02d}",
                    "description": profile["description"],
                    "category": categories[profile["category"]],
                    "rice_type": profile["type"],
                    "origin": rng.choice(profile["origins"]),
                    "brand": f"{brand} #{index:02d}",
                    "main_image": "",
                    "is_active": True,
                },
            )
            products.append(product)

            base_price = rng.randrange(
                profile["base_price"][0] // 100_000,
                profile["base_price"][1] // 100_000 + 1,
            ) * 100_000
            for weight, multiplier in ((5, Decimal("1")), (10, Decimal("1.90")), (20, Decimal("3.70"))):
                variant, _ = ProductVariant.objects.update_or_create(
                    product=product,
                    weight_kg=weight,
                    defaults={
                        "price": (Decimal(base_price) * multiplier).quantize(Decimal("1")),
                        "stock_quantity": stock_per_variant,
                        "sku": f"SEED-RICE-{index:04d}-{weight}KG",
                        "is_active": True,
                    },
                )
                variants.append(variant)
                initial_stock[variant.pk] = stock_per_variant
        return products, variants, initial_stock

    def create_discounts(self, count, order_count, rng):
        result = []
        for index in range(1, count + 1):
            discount_type = (
                DiscountCode.DiscountType.PERCENTAGE
                if index % 2
                else DiscountCode.DiscountType.FIXED
            )
            value = (
                Decimal(rng.randint(5, 20))
                if discount_type == DiscountCode.DiscountType.PERCENTAGE
                else Decimal(rng.choice([250_000, 500_000, 750_000, 1_000_000]))
            )
            discount, _ = DiscountCode.objects.update_or_create(
                code=f"{DISCOUNT_CODE_PREFIX}{index:03d}",
                defaults={
                    "discount_type": discount_type,
                    "value": value,
                    "minimum_order_amount": Decimal(rng.choice([0, 3_000_000, 5_000_000])),
                    "maximum_discount_amount": Decimal(1_500_000),
                    "usage_limit": max(order_count + 10, 10),
                    "is_active": True,
                },
            )
            result.append(discount)
        return result

    def create_carts(self, users, variants, rng):
        for user in users:
            if rng.random() > 0.75:
                continue
            cart, _ = Cart.objects.get_or_create(user=user)
            for variant in rng.sample(variants, k=min(rng.randint(1, 3), len(variants))):
                CartItem.objects.update_or_create(
                    cart=cart,
                    variant=variant,
                    defaults={"quantity": rng.randint(1, 3)},
                )

    def create_orders(self, count, users, products, variants, discounts, rng):
        product_variants = {}
        for variant in variants:
            product_variants.setdefault(variant.product_id, []).append(variant)
        variants_by_id = {variant.pk: variant for variant in variants}
        reserved_stock = {}

        for index in range(1, count + 1):
            user = users[(index - 1) % len(users)]
            candidate_products = rng.sample(
                products,
                k=min(rng.randint(1, 3), len(products)),
            )
            chosen_variants = [
                rng.choice(product_variants[product.pk])
                for product in candidate_products
            ]
            quantities = [rng.randint(1, 3) for _ in chosen_variants]
            subtotal = sum(
                (
                    variants_by_id[variant.pk].price * quantity
                    for variant, quantity in zip(chosen_variants, quantities)
                ),
                Decimal("0.00"),
            )

            discount = None
            discount_amount = Decimal("0.00")
            if discounts and index % 3 == 0:
                candidate_discount = discounts[(index // 3 - 1) % len(discounts)]
                if subtotal >= candidate_discount.minimum_order_amount:
                    discount = candidate_discount
            if discount is not None:
                if discount.discount_type == DiscountCode.DiscountType.PERCENTAGE:
                    discount_amount = (
                        subtotal * discount.value / Decimal("100")
                    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                else:
                    discount_amount = discount.value
                if discount.maximum_discount_amount is not None:
                    discount_amount = min(
                        discount_amount,
                        discount.maximum_discount_amount,
                    )
                discount_amount = min(discount_amount, subtotal)

            order_uuid = uuid.uuid5(ORDER_NAMESPACE, f"seed-order-{index:06d}")
            existing_order = Order.objects.filter(order_number=order_uuid).first()
            if existing_order and not existing_order.user.email.startswith(
                USER_EMAIL_PREFIX
            ):
                raise CommandError(
                    f"Refusing to overwrite order {order_uuid} because it is not "
                    "marked as seed data."
                )
            status = ORDER_STATUSES[(index - 1) % len(ORDER_STATUSES)]
            order, _ = Order.objects.update_or_create(
                order_number=order_uuid,
                defaults={
                    "user": user,
                    "status": status,
                    "shipping_address": (
                        f"نشانی کاملاً ساختگی آزمایشی، شهر {rng.choice(FAKE_CITIES)}، "
                        f"بلوار نمونه، پلاک {index}"
                    ),
                    "phone_number": user.phone_number,
                    "subtotal": subtotal,
                    "discount_amount": discount_amount,
                    "total": subtotal - discount_amount,
                    "discount_code": discount,
                },
            )
            order.items.all().delete()
            for variant, quantity in zip(chosen_variants, quantities):
                OrderItem.objects.create(
                    order=order,
                    variant=variant,
                    product_name=variant.product.name,
                    weight_kg=variant.weight_kg,
                    sku=variant.sku,
                    quantity=quantity,
                    unit_price=variant.price,
                )
                if status != Order.Status.CANCELLED:
                    reserved_stock[variant.pk] = (
                        reserved_stock.get(variant.pk, 0) + quantity
                    )

            if discount is not None:
                DiscountRedemption.objects.update_or_create(
                    order=order,
                    defaults={"discount": discount, "user": user},
                )

            payment_status = self.payment_status_for_order(status)
            paid_at = order.created_at if payment_status == Payment.Status.SUCCEEDED else None
            Payment.objects.update_or_create(
                order=order,
                defaults={
                    "amount": order.total,
                    "status": payment_status,
                    "provider": Payment.Provider.MOCK,
                    "transaction_id": f"seed-payment-{order_uuid.hex}",
                    "paid_at": paid_at,
                },
            )
        return reserved_stock

    @staticmethod
    def payment_status_for_order(order_status):
        if order_status in {
            Order.Status.PAID,
            Order.Status.PROCESSING,
            Order.Status.SHIPPED,
            Order.Status.DELIVERED,
        }:
            return Payment.Status.SUCCEEDED
        if order_status == Order.Status.CANCELLED:
            return Payment.Status.FAILED
        return Payment.Status.PENDING

    @staticmethod
    def apply_reserved_stock(initial_stock, reserved_stock):
        for variant_id, stock in initial_stock.items():
            ProductVariant.objects.filter(pk=variant_id).update(
                stock_quantity=stock - reserved_stock.get(variant_id, 0)
            )

    def clear_seed_data(self):
        counts = {}
        seed_users = User.objects.filter(
            email__startswith=USER_EMAIL_PREFIX,
            email__endswith="@example.invalid",
            phone_number__startswith=USER_PHONE_PREFIX,
        )
        seed_user_ids = list(seed_users.values_list("pk", flat=True))

        seed_orders = Order.objects.filter(user_id__in=seed_user_ids)
        counts["payments"] = Payment.objects.filter(order__in=seed_orders).count()
        Payment.objects.filter(order__in=seed_orders).delete()
        counts["orders"] = seed_orders.count()
        seed_orders.delete()
        seed_carts = Cart.objects.filter(user_id__in=seed_user_ids)
        counts["cart_items"] = CartItem.objects.filter(cart__in=seed_carts).count()
        counts["carts"] = seed_carts.count()
        seed_carts.delete()

        seed_products = Product.objects.filter(slug__startswith=PRODUCT_SLUG_PREFIX)
        variant_ids = ProductVariant.objects.filter(
            product__in=seed_products
        ).values_list("pk", flat=True)
        external_cart_usage = CartItem.objects.filter(
            variant_id__in=variant_ids
        ).exclude(cart__user_id__in=seed_user_ids).exists()
        external_order_usage = OrderItem.objects.filter(
            variant_id__in=variant_ids
        ).exclude(order__user_id__in=seed_user_ids).exists()

        if external_cart_usage or external_order_usage:
            counts["preserved_products"] = seed_products.count()
        else:
            counts["products"] = seed_products.count()
            seed_products.delete()

        seed_categories = Category.objects.filter(
            slug__startswith=CATEGORY_SLUG_PREFIX
        )
        safe_categories = seed_categories.filter(products__isnull=True)
        counts["categories"] = safe_categories.count()
        counts["preserved_categories"] = seed_categories.exclude(
            pk__in=safe_categories.values("pk")
        ).count()
        safe_categories.delete()

        seed_discounts = DiscountCode.objects.filter(
            code__startswith=DISCOUNT_CODE_PREFIX
        )
        unsafe_discount_ids = DiscountRedemption.objects.filter(
            discount__in=seed_discounts
        ).exclude(user_id__in=seed_user_ids).values_list("discount_id", flat=True)
        safe_discounts = seed_discounts.exclude(pk__in=unsafe_discount_ids).exclude(
            orders__user_id__in=User.objects.exclude(pk__in=seed_user_ids)
        )
        counts["discounts"] = safe_discounts.count()
        counts["preserved_discounts"] = seed_discounts.exclude(
            pk__in=safe_discounts.values("pk")
        ).count()
        safe_discounts.delete()

        protected_user_ids = DiscountRedemption.objects.filter(
            user_id__in=seed_user_ids
        ).exclude(order__user_id__in=seed_user_ids).values_list("user_id", flat=True)
        safe_users = seed_users.exclude(pk__in=protected_user_ids)
        counts["users"] = safe_users.count()
        counts["preserved_users"] = seed_users.exclude(
            pk__in=safe_users.values("pk")
        ).count()
        safe_users.delete()
        return counts

    @staticmethod
    def format_counts(title, counts):
        details = ", ".join(f"{key}={value}" for key, value in counts.items())
        return f"{title}: {details or 'no records'}"
