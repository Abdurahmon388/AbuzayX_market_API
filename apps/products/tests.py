import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from .models import Category, Product

User = get_user_model()

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_user():
    return User.objects.create_user(
        username="admin", email="admin@example.com", password="AdminPass123!",
        role=User.Role.ADMIN, is_staff=True,
    )


@pytest.fixture
def regular_user():
    return User.objects.create_user(
        username="shopper", email="shopper@example.com", password="ShopperPass123!"
    )


@pytest.fixture
def admin_client(admin_user):
    client = APIClient()
    client.force_authenticate(user=admin_user)
    return client


@pytest.fixture
def user_client(regular_user):
    client = APIClient()
    client.force_authenticate(user=regular_user)
    return client


@pytest.fixture
def category(admin_user):
    return Category.objects.create(name="Phones")


@pytest.fixture
def product(category, admin_user):
    return Product.objects.create(
        category=category, name="iPhone 15", price="999.99", stock=10, created_by=admin_user
    )


def test_anyone_can_list_products(product):
    client = APIClient()
    response = client.get("/api/products/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["count"] == 1


def test_regular_user_cannot_create_product(user_client, category):
    response = user_client.post(
        "/api/products/", {"name": "Galaxy S24", "price": "899.99", "stock": 5, "category_id": category.id}
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_admin_can_create_product(admin_client, category):
    response = admin_client.post(
        "/api/products/", {"name": "Galaxy S24", "price": "899.99", "stock": 5, "category_id": category.id}
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert Product.objects.filter(name="Galaxy S24").exists()


def test_admin_can_update_and_delete_product(admin_client, product):
    response = admin_client.patch(f"/api/products/{product.slug}/", {"price": "1099.99"})
    assert response.status_code == status.HTTP_200_OK
    product.refresh_from_db()
    assert str(product.price) == "1099.99"

    response = admin_client.delete(f"/api/products/{product.slug}/")
    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_product_filter_by_min_price(category):
    Product.objects.create(category=category, name="Cheap Phone", price="100.00", stock=5)
    Product.objects.create(category=category, name="Expensive Phone", price="2000.00", stock=5)
    client = APIClient()
    response = client.get("/api/products/", {"min_price": "500"})
    names = [item["name"] for item in response.data["results"]]
    assert names == ["Expensive Phone"]


def test_product_search_by_name(category):
    Product.objects.create(category=category, name="iPhone 15", price="999.99", stock=5)
    Product.objects.create(category=category, name="Galaxy S24", price="899.99", stock=5)
    client = APIClient()
    response = client.get("/api/products/", {"search": "iPhone"})
    names = [item["name"] for item in response.data["results"]]
    assert names == ["iPhone 15"]


def test_only_admin_can_create_category(user_client, admin_client):
    response = user_client.post("/api/categories/", {"name": "Laptops"})
    assert response.status_code == status.HTTP_403_FORBIDDEN

    response = admin_client.post("/api/categories/", {"name": "Laptops"})
    assert response.status_code == status.HTTP_201_CREATED
