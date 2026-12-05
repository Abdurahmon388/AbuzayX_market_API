from django.urls import path

from .views import (
    AdminOrderListView,
    AdminOrderStatusUpdateView,
    MyOrderDetailView,
    MyOrderListCreateView,
)

urlpatterns = [
    path("orders/", MyOrderListCreateView.as_view(), name="my-orders"),
    path("orders/<int:pk>/", MyOrderDetailView.as_view(), name="order-detail"),
    path("admin/orders/", AdminOrderListView.as_view(), name="admin-order-list"),
    path("admin/orders/<int:pk>/status/", AdminOrderStatusUpdateView.as_view(), name="admin-order-status"),
]
