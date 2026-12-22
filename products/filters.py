from django_filters import rest_framework as filters
from django.db.models import Exists, OuterRef

from .models import Product, ProductVariant


class ProductFilter(filters.FilterSet):
    category = filters.CharFilter(field_name="category__slug")
    weight_kg = filters.NumberFilter(method="filter_weight")
    min_price = filters.NumberFilter(method="filter_price")
    max_price = filters.NumberFilter(method="filter_price")

    class Meta:
        model = Product
        fields = ["rice_type", "category", "weight_kg", "min_price", "max_price"]

    def filter_weight(self, queryset, name, value):
        return queryset.filter(
            variants__weight_kg=value,
            variants__is_active=True,
        )

    def filter_price(self, queryset, name, value):
        return queryset

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        if not self.form.is_valid():
            return queryset
        minimum = self.form.cleaned_data.get("min_price")
        maximum = self.form.cleaned_data.get("max_price")
        if minimum is None and maximum is None:
            return queryset

        variants = ProductVariant.objects.filter(
            product_id=OuterRef("pk"),
            is_active=True,
        )
        if minimum is not None:
            variants = variants.filter(price__gte=minimum)
        if maximum is not None:
            variants = variants.filter(price__lte=maximum)
        return queryset.filter(Exists(variants))
