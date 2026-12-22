from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from accounts.permissions import IsStoreAdmin
from cart.services import cart_subtotal, get_cart

from .models import DiscountCode
from .serializers import (
    DiscountCodeSerializer,
    DiscountPreviewSerializer,
    ValidateDiscountSerializer,
)
from .services import calculate_discount


class DiscountCodeViewSet(viewsets.ModelViewSet):
    queryset = DiscountCode.objects.all()
    serializer_class = DiscountCodeSerializer
    permission_classes = [IsStoreAdmin]


class ValidateDiscountView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=ValidateDiscountSerializer,
        responses=DiscountPreviewSerializer,
    )
    def post(self, request):
        serializer = ValidateDiscountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = get_cart(request.user)
        subtotal = cart_subtotal(cart)
        if not cart.items.exists():
            raise ValidationError({"cart": "Cannot apply a discount to an empty cart."})
        discount, amount = calculate_discount(
            serializer.validated_data["code"],
            subtotal,
        )
        return Response(
            {
                "code": discount.code,
                "subtotal": subtotal,
                "discount_amount": amount,
                "total": subtotal - amount,
            }
        )
