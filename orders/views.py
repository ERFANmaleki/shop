from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from accounts.permissions import IsStoreAdmin

from .models import Order
from .serializers import CreateOrderSerializer, OrderSerializer, OrderStatusSerializer
from .services import cancel_order, create_order, update_order_status


class CreateOrderView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=CreateOrderSerializer,
        responses={201: OrderSerializer},
    )
    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = create_order(request.user, **serializer.validated_data)
        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED,
        )


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Order.objects.none()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    lookup_value_regex = r"\d+"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Order.objects.none()
        queryset = (
            Order.objects.select_related("discount_code")
            .prefetch_related("items")
        )
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        if user.role == user.Role.ADMIN:
            return queryset
        return queryset.filter(user=user)

    @action(detail=True, methods=["post"])
    @extend_schema(request=None, responses=OrderSerializer)
    def cancel(self, request, pk=None):
        order = cancel_order(request.user, pk)
        return Response(self.get_serializer(order).data)

    @action(
        detail=True,
        methods=["patch"],
        permission_classes=[IsStoreAdmin],
    )
    @extend_schema(request=OrderStatusSerializer, responses=OrderSerializer)
    def status(self, request, pk=None):
        serializer = OrderStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = update_order_status(pk, serializer.validated_data["status"])
        return Response(self.get_serializer(order).data)
