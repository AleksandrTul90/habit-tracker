"""
Пагинация списка привычек.
"""
from rest_framework.pagination import LimitOffsetPagination


class HabitPagination(LimitOffsetPagination):
    """Пагинация: по 5 привычек на страницу (limit/offset/count/results)."""

    default_limit = 5
    max_limit = 100
