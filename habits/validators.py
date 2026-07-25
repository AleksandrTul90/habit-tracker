"""
Валидаторы привычек.
"""
from rest_framework.exceptions import ValidationError


def validate_pleasant_habit(addition_habit):
    """В связанные привычки могут попадать только приятные привычки."""
    if addition_habit and not addition_habit.reward_action:
        raise ValidationError(
            "В связанные привычки могут попадать только привычки "
            "с признаком приятной привычки."
        )


def validate_reward_and_related(reward, addition_habit):
    """Нельзя одновременно указать вознаграждение и связанную привычку."""
    if reward and addition_habit:
        raise ValidationError(
            "Нельзя одновременно указать вознаграждение и связанную привычку. "
            "Заполните только одно из двух полей."
        )


def validate_time_to_complete(time_to_complete):
    """Время выполнения не больше 120 секунд."""
    if time_to_complete is not None and time_to_complete > 120:
        raise ValidationError(
            "Время выполнения должно быть не больше 120 секунд."
        )


def validate_pleasant_has_no_reward(reward_action, reward, addition_habit):
    """У приятной привычки не может быть вознаграждения или связанной привычки."""
    if reward_action and (reward or addition_habit):
        raise ValidationError(
            "У приятной привычки не может быть вознаграждения "
            "или связанной привычки."
        )


def validate_periodicity(periodicity):
    """Нельзя выполнять привычку реже, чем 1 раз в 7 дней."""
    if periodicity is not None and periodicity > 7:
        raise ValidationError(
            "Нельзя выполнять привычку реже, чем 1 раз в 7 дней."
        )
    if periodicity is not None and periodicity < 1:
        raise ValidationError("Периодичность должна быть не меньше 1 дня.")
