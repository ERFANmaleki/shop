from rest_framework import status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from .models import Payment
from .serializers import InitiatePaymentSerializer, PaymentSerializer
from .services import initiate_payment, verify_payment


class PaymentInitiateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=InitiatePaymentSerializer,
        responses={200: PaymentSerializer, 201: PaymentSerializer},
    )
    def post(self, request):
        serializer = InitiatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment, created = initiate_payment(
            request.user,
            serializer.validated_data["order_id"],
        )
        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class PaymentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=PaymentSerializer)
    def get(self, request, payment_id):
        payment = get_object_or_404(
            Payment.objects.select_related("order"),
            pk=payment_id,
            order__user=request.user,
        )
        return Response(PaymentSerializer(payment).data)


class PaymentVerifyView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=None, responses=PaymentSerializer)
    def post(self, request, payment_id):
        payment = verify_payment(request.user, payment_id)
        response_status = (
            status.HTTP_200_OK
            if payment.status == Payment.Status.SUCCEEDED
            else status.HTTP_400_BAD_REQUEST
        )
        return Response(PaymentSerializer(payment).data, status=response_status)
