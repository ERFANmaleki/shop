from django.db.models import Min, Prefetch, Q
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from accounts.permissions import IsStoreAdmin

from .filters import ProductFilter
from .models import Category, Product, ProductImage, ProductVariant
from .serializers import (
    CategorySerializer,
    ProductImageSerializer,
    ProductSerializer,
    ProductVariantSerializer,
)


class AdminWriteViewSetMixin:
    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsStoreAdmin()]
        return [AllowAny()]


class CategoryViewSet(AdminWriteViewSetMixin, viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = "slug"

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated or user.role != user.Role.ADMIN:
            queryset = queryset.filter(is_active=True)
        return queryset


class ProductViewSet(AdminWriteViewSetMixin, viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    lookup_field = "slug"
    filterset_class = ProductFilter
    search_fields = ["name", "description", "brand", "origin"]
    ordering_fields = ["created_at", "price"]
    ordering = ["-created_at"]

    def get_queryset(self):
        user = self.request.user
        is_admin = user.is_authenticated and user.role == user.Role.ADMIN
        variants = ProductVariant.objects.all()
        if not is_admin:
            variants = variants.filter(is_active=True)
        queryset = (
            Product.objects.select_related("category")
            .prefetch_related(
                Prefetch("variants", queryset=variants),
                "additional_images",
            )
            .annotate(
                price=Min(
                    "variants__price",
                    filter=Q(variants__is_active=True),
                )
            )
        )
        if not is_admin:
            queryset = queryset.filter(
                is_active=True,
                category__is_active=True,
                variants__is_active=True,
            ).distinct()
        return queryset


class ProductVariantViewSet(AdminWriteViewSetMixin, viewsets.ModelViewSet):
    queryset = ProductVariant.objects.select_related("product")
    serializer_class = ProductVariantSerializer
    filterset_fields = ["product", "weight_kg", "is_active"]
    search_fields = ["sku", "product__name"]
    ordering_fields = ["price", "weight_kg"]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated or user.role != user.Role.ADMIN:
            queryset = queryset.filter(
                is_active=True,
                product__is_active=True,
                product__category__is_active=True,
            )
        return queryset


class ProductImageViewSet(AdminWriteViewSetMixin, viewsets.ModelViewSet):
    queryset = ProductImage.objects.select_related("product")
    serializer_class = ProductImageSerializer
    filterset_fields = ["product"]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated or user.role != user.Role.ADMIN:
            queryset = queryset.filter(
                product__is_active=True,
                product__category__is_active=True,
            )
        return queryset
