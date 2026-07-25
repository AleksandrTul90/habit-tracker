"""
Админка приложения habits.
"""
from django.contrib import admin

from habits.models import Habit


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    """Админка привычек."""

    list_display = (
        "id",
        "action",
        "user",
        "time",
        "place",
        "reward_action",
        "periodicity",
        "is_public",
    )
    list_filter = ("reward_action", "is_public", "periodicity")
    search_fields = ("action", "place", "user__email")
