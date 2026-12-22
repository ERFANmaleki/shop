from django.urls import path

from .views import PaymentDetailView, PaymentInitiateView, PaymentVerifyView

urlpatterns = [
    path("", PaymentInitiateView.as_view(), name="payment-initiate"),
    path("<int:payment_id>/", PaymentDetailView.as_view(), name="payment-detail"),
    path("<int:payment_id>/verify/", PaymentVerifyView.as_view(), name="payment-verify"),
]
