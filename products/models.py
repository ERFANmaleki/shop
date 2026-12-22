from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    class RiceType(models.TextChoices):
        HASHEMI = "HASHEMI", "Hashemi"
        TAROM = "TAROM", "Tarom"
        SADRI = "SADRI", "Sadri"
        GHAJAR = "GHAJAR", "Ghajar"
        OTHER = "OTHER", "Other"

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
    )
    rice_type = models.CharField(max_length=20, choices=RiceType.choices)
    origin = models.CharField(max_length=120)
    brand = models.CharField(max_length=120)
    main_image = models.ImageField(upload_to="products/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_active", "-created_at"]),
            models.Index(fields=["rice_type", "is_active"]),
            models.Index(fields=["category", "is_active"]),
        ]

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="additional_images",
    )
    image = models.ImageField(upload_to="products/gallery/")
    alt_text = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"Image for {self.product.name}"


class ProductVariant(models.Model):
    class Weight(models.IntegerChoices):
        FIVE_KG = 5, "5 kg"
        TEN_KG = 10, "10 kg"
        TWENTY_KG = 20, "20 kg"

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants",
    )
    weight_kg = models.PositiveSmallIntegerField(choices=Weight.choices)
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    stock_quantity = models.PositiveIntegerField(default=0)
    sku = models.CharField(max_length=64, unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["weight_kg"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "weight_kg"],
                name="unique_product_variant_weight",
            ),
        ]
        indexes = [
            models.Index(fields=["is_active", "price"]),
            models.Index(fields=["weight_kg", "is_active"]),
        ]

    def __str__(self):
        return f"{self.product.name} - {self.weight_kg} kg"
