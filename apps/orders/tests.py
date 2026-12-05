import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.cart.models import Cart, CartItem
from apps.products.models import Category, Product

from .models import Order

User = get_user_model()

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_user():
    return User.objects.create_user(
        username="admin", password="AdminPass123!", role=User.Role.ADMIN, is_staff=True
    )


@pytest.fixture
def buyer():
    return User.objects.create_user(username="buyer", password="BuyerPass123!")


@pytest.fixture
def other_user():
    return User.objects.create_user(username="other", password="OtherPass123!")


@pytest.fixture
def product():
    category = Category.objects.create(name="Phones")
    return Product.objects.create(category=category, name="iPhone 15", price="500.00", stock=3)


@pytest.fixture
def buyer_client_with_cart(buyer, product):
    client = APIClient()
    client.force_authenticate(user=buyer)
    cart = Cart.objects.create(user=buyer)
    CartItem.objects.create(cart=cart, product=product, quantity=2)
    return client


@pytest.fixture
def admin_client(admin_user):
    client = APIClient()
    client.force_authenticate(user=admin_user)
    return client


def test_checkout_creates_order_and_decrements_stock(buyer_client_with_cart, product):
    response = buyer_client_with_cart.post("/api/orders/", {"shipping_address": "Tashkent"})
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["status"] == "pending"
    assert response.data["total_price"] == "1000.00"

    product.refresh_from_db()
    assert product.stock == 1


def test_checkout_fails_with_empty_cart(buyer):
    client = APIClient()
    client.force_authenticate(user=buyer)
    response = client.post("/api/orders/", {"shipping_address": "Tashkent"})
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_checkout_fails_when_quantity_exceeds_stock(buyer, product):
    client = APIClient()
    client.force_authenticate(user=buyer)
    cart = Cart.objects.create(user=buyer)
    CartItem.objects.create(cart=cart, product=product, quantity=999)
    response = client.post("/api/orders/", {"shipping_address": "Tashkent"})
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_checkout_clears_the_cart(buyer_client_with_cart, buyer):
    buyer_client_with_cart.post("/api/orders/", {"shipping_address": "Tashkent"})
    cart = Cart.objects.get(user=buyer)
    assert cart.items.count() == 0


def test_user_sees_only_their_own_orders(buyer_client_with_cart, other_user):
    buyer_client_with_cart.post("/api/orders/", {"shipping_address": "Tashkent"})

    other_client = APIClient()
    other_client.force_authenticate(user=other_user)
    response = other_client.get("/api/orders/")
    assert response.data["count"] == 0


def test_user_cannot_view_someone_elses_order_detail(buyer_client_with_cart, other_user):
    create_response = buyer_client_with_cart.post("/api/orders/", {"shipping_address": "Tashkent"})
    order_id = create_response.data["id"]

    other_client = APIClient()
    other_client.force_authenticate(user=other_user)
    response = other_client.get(f"/api/orders/{order_id}/")
    # DRF's object-level permission check returns 403 (not 404) by default.
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_regular_user_cannot_update_order_status(buyer_client_with_cart):
    create_response = buyer_client_with_cart.post("/api/orders/", {"shipping_address": "Tashkent"})
    order_id = create_response.data["id"]
    response = buyer_client_with_cart.patch(
        f"/api/admin/orders/{order_id}/status/", {"status": "confirmed"}
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_admin_can_progress_order_through_valid_statuses(buyer_client_with_cart, admin_client):
    create_response = buyer_client_with_cart.post("/api/orders/", {"shipping_address": "Tashkent"})
    order_id = create_response.data["id"]

    response = admin_client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "confirmed"})
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "confirmed"

    response = admin_client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "shipped"})
    assert response.data["status"] == "shipped"

    response = admin_client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "delivered"})
    assert response.data["status"] == "delivered"


def test_admin_cannot_skip_statuses(buyer_client_with_cart, admin_client):
    create_response = buyer_client_with_cart.post("/api/orders/", {"shipping_address": "Tashkent"})
    order_id = create_response.data["id"]
    # pending -> shipped is not an allowed transition
    response = admin_client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "shipped"})
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_cancelling_order_restocks_products(buyer_client_with_cart, admin_client, product):
    create_response = buyer_client_with_cart.post("/api/orders/", {"shipping_address": "Tashkent"})
    order_id = create_response.data["id"]
    product.refresh_from_db()
    assert product.stock == 1

    response = admin_client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "cancelled"})
    assert response.status_code == status.HTTP_200_OK

    product.refresh_from_db()
    assert product.stock == 3


def test_admin_order_list_shows_every_order(buyer_client_with_cart, admin_client):
    buyer_client_with_cart.post("/api/orders/", {"shipping_address": "Tashkent"})
    response = admin_client.get("/api/admin/orders/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["count"] == 1
