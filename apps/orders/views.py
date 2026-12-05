from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from apps.common.permissions import IsAdminRole, IsOwnerOrAdmin

from .models import Order
from .serializers import (
    CreateOrderSerializer,
    OrderSerializer,
    UpdateOrderStatusSerializer,
)


@extend_schema(tags=["Orders"])
class MyOrderListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/orders/      - the logged-in user's own order history.
    POST /api/orders/      - checkout: turn the current cart into an order.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items")

    def get_serializer_class(self):
        return CreateOrderSerializer if self.request.method == "POST" else OrderSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["Orders"])
class MyOrderDetailView(generics.RetrieveAPIView):
    """GET /api/orders/<id>/ - owner or admin only."""

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    queryset = Order.objects.prefetch_related("items")


@extend_schema(tags=["Admin · Orders"])
class AdminOrderListView(generics.ListAPIView):
    """GET /api/admin/orders/ - every order in the system, for admins."""

    serializer_class = OrderSerializer
    permission_classes = [IsAdminRole]
    queryset = Order.objects.select_related("user").prefetch_related("items")
    filterset_fields = ["status", "user"]
    search_fields = ["user__username", "shipping_address"]


@extend_schema(tags=["Admin · Orders"])
class AdminOrderStatusUpdateView(generics.UpdateAPIView):
    """PATCH /api/admin/orders/<id>/status/ {"status": "shipped"} - admin only."""

    serializer_class = UpdateOrderStatusSerializer
    permission_classes = [IsAdminRole]
    queryset = Order.objects.all()
    http_method_names = ["patch", "options"]

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        order = self.get_object()
        return Response(OrderSerializer(order).data)
