from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CreateOrderView, OrderViewSet

router = DefaultRouter()
router.register("", OrderViewSet, basename="order")

urlpatterns = [
    path("create/", CreateOrderView.as_view(), name="order-create"),
    path("", include(router.urls)),
]
