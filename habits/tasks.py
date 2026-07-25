"""
Celery-задачи для напоминаний о привычках.
"""
import logging

from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from habits.services.telegram import build_habit_message, send_telegram_message

logger = logging.getLogger(__name__)


def process_habit_reminders():
    """
    Сервисная функция: проходит по всем полезным привычкам
    и отправляет напоминания с учётом времени и периодичности.
    """
    now = timezone.localtime(timezone.now())
    current_time = now.time().replace(second=0, microsecond=0)
    sent_count = 0

    habits = Habit.objects.filter(
        reward_action=False,
        user__telegram_chat_id__isnull=False,
    ).exclude(user__telegram_chat_id="")

    for habit in habits.select_related("user", "addition_habit"):
        habit_time = habit.time.replace(second=0, microsecond=0)
        if habit_time != current_time:
            continue

        if habit.last_reminder:
            last = timezone.localtime(habit.last_reminder)
            days_passed = (now.date() - last.date()).days
            if days_passed < habit.periodicity:
                continue

        message = build_habit_message(habit)
        success = send_telegram_message(habit.user.telegram_chat_id, message)
        if success:
            habit.last_reminder = now
            habit.save(update_fields=["last_reminder"])
            sent_count += 1
            logger.info("Отправлено напоминание для привычки id=%s", habit.id)

    return sent_count


@shared_task
def send_habit_reminders():
    """Периодическая задача: проверка и отправка напоминаний раз в минуту."""
    return process_habit_reminders()
