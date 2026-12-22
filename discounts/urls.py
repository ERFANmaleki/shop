from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DiscountCodeViewSet, ValidateDiscountView

router = DefaultRouter()
router.register("codes", DiscountCodeViewSet, basename="discount-code")

urlpatterns = [
    path("validate/", ValidateDiscountView.as_view(), name="discount-validate"),
    path("", include(router.urls)),
]
