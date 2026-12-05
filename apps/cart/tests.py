import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.products.models import Category, Product

from .models import Cart

User = get_user_model()

pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    return User.objects.create_user(username="shopper", password="ShopperPass123!")


@pytest.fixture
def client(user):
    api_client = APIClient()
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def product():
    category = Category.objects.create(name="Phones")
    return Product.objects.create(category=category, name="iPhone 15", price="999.99", stock=5)


def test_cart_is_created_on_first_access(user, client):
    assert not Cart.objects.filter(user=user).exists()
    response = client.get("/api/cart/")
    assert response.status_code == status.HTTP_200_OK
    assert Cart.objects.filter(user=user).exists()
    assert response.data["total_items"] == 0


def test_add_item_to_cart(client, product):
    response = client.post("/api/cart/items/", {"product_id": product.id, "quantity": 2})
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["total_items"] == 2
    assert response.data["total_price"] == "1999.98"


def test_adding_same_product_increments_quantity(client, product):
    client.post("/api/cart/items/", {"product_id": product.id, "quantity": 1})
    response = client.post("/api/cart/items/", {"product_id": product.id, "quantity": 2})
    assert response.data["items"][0]["quantity"] == 3


def test_cannot_add_more_than_stock(client, product):
    response = client.post("/api/cart/items/", {"product_id": product.id, "quantity": 99})
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_update_cart_item_quantity(client, product):
    add_response = client.post("/api/cart/items/", {"product_id": product.id, "quantity": 1})
    item_id = add_response.data["items"][0]["id"]
    response = client.patch(f"/api/cart/items/{item_id}/", {"quantity": 3})
    assert response.status_code == status.HTTP_200_OK
    assert response.data["items"][0]["quantity"] == 3


def test_remove_cart_item(client, product):
    add_response = client.post("/api/cart/items/", {"product_id": product.id, "quantity": 1})
    item_id = add_response.data["items"][0]["id"]
    response = client.delete(f"/api/cart/items/{item_id}/")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    cart_response = client.get("/api/cart/")
    assert cart_response.data["total_items"] == 0


def test_cart_requires_authentication():
    response = APIClient().get("/api/cart/")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
