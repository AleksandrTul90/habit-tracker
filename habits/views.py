"""
Представления приложения habits.
"""
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated

from habits.models import Habit
from habits.paginators import HabitPagination
from habits.permissions import IsOwner
from habits.serializers import HabitPublicSerializer, HabitSerializer


class HabitListCreateView(generics.ListCreateAPIView):
    """Список привычек текущего пользователя и создание привычки."""

    serializer_class = HabitSerializer
    permission_classes = (IsAuthenticated,)
    pagination_class = HabitPagination

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class HabitRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """Просмотр, редактирование и удаление своей привычки."""

    serializer_class = HabitSerializer
    permission_classes = (IsAuthenticated, IsOwner)

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)


class HabitPublicListView(generics.ListAPIView):
    """Список публичных привычек (без редактирования)."""

    queryset = Habit.objects.filter(is_public=True)
    serializer_class = HabitPublicSerializer
    permission_classes = (AllowAny,)
    pagination_class = HabitPagination
