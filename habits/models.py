"""
Модель привычки.
"""
from django.conf import settings
from django.db import models


class Habit(models.Model):
    """
    Привычка: «я буду [ДЕЙСТВИЕ] в [ВРЕМЯ] в [МЕСТО]».

    Полезная привычка — reward_action=False.
    Приятная привычка — reward_action=True (можно указать как связанную).
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
    )
    place = models.CharField(max_length=255, verbose_name="Место")
    time = models.TimeField(verbose_name="Время")
    action = models.CharField(max_length=255, verbose_name="Действие")
    reward_action = models.BooleanField(
        default=False,
        verbose_name="Признак приятной привычки",
        help_text="True — приятная привычка, False — полезная",
    )
    addition_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        verbose_name="Связанная привычка",
        blank=True,
        null=True,
        related_name="main_habits",
    )
    periodicity = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Периодичность (дни)",
        help_text="Как часто выполнять привычку (в днях). Не реже 1 раза в 7 дней.",
    )
    reward = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Вознаграждение",
    )
    time_to_complete = models.PositiveSmallIntegerField(
        verbose_name="Время на выполнение (сек)",
        help_text="Время выполнения в секундах, не больше 120.",
    )
    is_public = models.BooleanField(
        default=False,
        verbose_name="Признак публичности",
    )
    last_reminder = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="Время последнего напоминания",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создана")

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ("-created_at",)

    def __str__(self):
        return f"Я буду {self.action} в {self.time} в {self.place}"
