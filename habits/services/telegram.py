"""
Сервис отправки уведомлений в Telegram.
"""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def send_telegram_message(chat_id: str, text: str) -> bool:
    """
    Отправляет сообщение пользователю в Telegram.

    :param chat_id: идентификатор чата
    :param text: текст сообщения
    :return: True, если отправка успешна
    """
    if not chat_id or not settings.TELEGRAM_BOT_TOKEN:
        logger.warning("Не задан chat_id или TELEGRAM_BOT_TOKEN")
        return False

    url = f"{settings.TELEGRAM_URL}{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except requests.RequestException as exc:
        logger.error("Ошибка отправки в Telegram: %s", exc)
        return False


def build_habit_message(habit) -> str:
    """Формирует текст напоминания о привычке."""
    message = (
        f"Напоминание о привычке!\n"
        f"Я буду {habit.action} в {habit.time.strftime('%H:%M')} "
        f"в {habit.place}."
    )
    if habit.reward:
        message += f"\nВознаграждение: {habit.reward}"
    elif habit.addition_habit:
        message += f"\nСвязанная привычка: {habit.addition_habit.action}"
    return message
