"""
Сериализаторы приложения habits.
"""
from rest_framework import serializers

from habits.models import Habit
from habits.validators import (
    validate_periodicity,
    validate_pleasant_habit,
    validate_pleasant_has_no_reward,
    validate_reward_and_related,
    validate_time_to_complete,
)


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор привычки."""

    class Meta:
        model = Habit
        fields = (
            "id",
            "user",
            "place",
            "time",
            "action",
            "reward_action",
            "addition_habit",
            "periodicity",
            "reward",
            "time_to_complete",
            "is_public",
            "last_reminder",
            "created_at",
        )
        read_only_fields = ("id", "user", "last_reminder", "created_at")

    def validate(self, attrs):
        reward = attrs.get("reward")
        addition_habit = attrs.get("addition_habit")
        time_to_complete = attrs.get("time_to_complete")
        reward_action = attrs.get("reward_action")
        periodicity = attrs.get("periodicity")

        if self.instance:
            if reward is None and "reward" not in attrs:
                reward = self.instance.reward
            if addition_habit is None and "addition_habit" not in attrs:
                addition_habit = self.instance.addition_habit
            if time_to_complete is None and "time_to_complete" not in attrs:
                time_to_complete = self.instance.time_to_complete
            if reward_action is None and "reward_action" not in attrs:
                reward_action = self.instance.reward_action
            if periodicity is None and "periodicity" not in attrs:
                periodicity = self.instance.periodicity

        validate_reward_and_related(reward, addition_habit)
        validate_time_to_complete(time_to_complete)
        validate_pleasant_habit(addition_habit)
        validate_pleasant_has_no_reward(reward_action, reward, addition_habit)
        validate_periodicity(periodicity)

        return attrs


class HabitPublicSerializer(serializers.ModelSerializer):
    """Сериализатор публичных привычек (только чтение)."""

    class Meta:
        model = Habit
        fields = (
            "id",
            "place",
            "time",
            "action",
            "reward_action",
            "periodicity",
            "reward",
            "time_to_complete",
            "is_public",
        )
        read_only_fields = fields
