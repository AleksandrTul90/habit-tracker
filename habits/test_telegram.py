"""
Тесты сервиса Telegram.
"""
from datetime import time
from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from habits.models import Habit
from habits.services.telegram import build_habit_message, send_telegram_message

User = get_user_model()


class TelegramServiceTestCase(TestCase):
    """Тесты отправки сообщений в Telegram."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="tg",
            email="tgserv@test.com",
            password="testpass123",
        )
        self.habit = Habit.objects.create(
            user=self.user,
            place="парк",
            time=time(8, 30),
            action="прогулка",
            reward_action=False,
            reward="чай",
            time_to_complete=60,
        )

    def test_build_habit_message(self):
        text = build_habit_message(self.habit)
        self.assertIn("прогулка", text)
        self.assertIn("парк", text)
        self.assertIn("чай", text)

    @override_settings(
        TELEGRAM_BOT_TOKEN="test-token",
        TELEGRAM_URL="https://api.telegram.org/bot",
    )
    @patch("habits.services.telegram.requests.post")
    def test_send_telegram_message_ok(self, mock_post):
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        result = send_telegram_message("123", "hello")
        self.assertTrue(result)
        mock_post.assert_called_once()

    def test_send_without_chat_id(self):
        self.assertFalse(send_telegram_message("", "hello"))
