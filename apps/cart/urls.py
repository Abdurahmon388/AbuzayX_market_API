from django.urls import path

from .views import AddCartItemView, CartItemDetailView, MyCartView

urlpatterns = [
    path("cart/", MyCartView.as_view(), name="my-cart"),
    path("cart/items/", AddCartItemView.as_view(), name="cart-add-item"),
    path("cart/items/<int:pk>/", CartItemDetailView.as_view(), name="cart-item-detail"),
]
