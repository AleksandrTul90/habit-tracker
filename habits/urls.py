"""
URL-маршруты приложения habits.
"""
from django.urls import path

from habits.views import (
    HabitListCreateView,
    HabitPublicListView,
    HabitRetrieveUpdateDestroyView,
)

app_name = "habits"

urlpatterns = [
    path("", HabitListCreateView.as_view(), name="habit-list-create"),
    path("public/", HabitPublicListView.as_view(), name="habit-public-list"),
    path(
        "<int:pk>/",
        HabitRetrieveUpdateDestroyView.as_view(),
        name="habit-detail",
    ),
]
