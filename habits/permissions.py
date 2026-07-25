"""
Права доступа к привычкам.
"""
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwner(BasePermission):
    """Доступ только к собственным привычкам."""

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


class IsOwnerOrReadOnlyPublic(BasePermission):
    """Владелец может всё; чужие публичные — только чтение."""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS and obj.is_public:
            return True
        return obj.user == request.user
