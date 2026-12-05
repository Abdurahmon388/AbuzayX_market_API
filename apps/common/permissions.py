"""Shared permission classes used across the API."""
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminRole(BasePermission):
    """Allows access only to users with role=admin or Django staff/superuser."""

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_staff or user.is_superuser or getattr(user, "role", None) == "admin")
        )


class IsAdminOrReadOnly(BasePermission):
    """Anyone can read (GET/HEAD/OPTIONS); only admins can write."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_staff or user.is_superuser or getattr(user, "role", None) == "admin")
        )


class IsOwnerOrAdmin(BasePermission):
    """Object-level permission: owner of the object, or an admin, may access it."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_staff or user.is_superuser or getattr(user, "role", None) == "admin":
            return True
        owner = getattr(obj, "user", None)
        return owner == user
