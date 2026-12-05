import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


def register(client, username="alice", password="StrongPass123!"):
    return client.post(
        "/api/auth/register/",
        {
            "username": username,
            "email": f"{username}@example.com",
            "password": password,
            "password2": password,
        },
        format="json",
    )


def test_register_creates_regular_user(client):
    response = register(client)
    assert response.status_code == status.HTTP_201_CREATED
    user = User.objects.get(username="alice")
    assert user.role == User.Role.USER
    assert user.check_password("StrongPass123!")


def test_register_password_mismatch_fails(client):
    response = client.post(
        "/api/auth/register/",
        {
            "username": "bob",
            "email": "bob@example.com",
            "password": "StrongPass123!",
            "password2": "DifferentPass123!",
        },
        format="json",
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_login_returns_access_and_refresh_tokens(client):
    register(client)
    response = client.post(
        "/api/auth/login/", {"username": "alice", "password": "StrongPass123!"}, format="json"
    )
    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data
    assert "refresh" in response.data
    assert response.data["user"]["username"] == "alice"


def test_login_wrong_password_fails(client):
    register(client)
    response = client.post(
        "/api/auth/login/", {"username": "alice", "password": "WrongPass"}, format="json"
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_me_requires_authentication(client):
    response = client.get("/api/auth/me/")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_me_returns_own_profile(client):
    register(client)
    login = client.post(
        "/api/auth/login/", {"username": "alice", "password": "StrongPass123!"}, format="json"
    )
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
    response = client.get("/api/auth/me/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["username"] == "alice"


def test_regular_user_cannot_access_admin_user_list(client):
    register(client)
    login = client.post(
        "/api/auth/login/", {"username": "alice", "password": "StrongPass123!"}, format="json"
    )
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
    response = client.get("/api/auth/admin/users/")
    assert response.status_code == status.HTTP_403_FORBIDDEN
