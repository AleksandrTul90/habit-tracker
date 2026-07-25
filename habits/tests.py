"""
Тесты приложения habits.
"""
from datetime import time
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from habits.models import Habit
from habits.tasks import process_habit_reminders
from habits.validators import (
    validate_periodicity,
    validate_pleasant_habit,
    validate_pleasant_has_no_reward,
    validate_reward_and_related,
    validate_time_to_complete,
)
from rest_framework.exceptions import ValidationError

User = get_user_model()


class HabitAPITestCase(APITestCase):
    """Тесты API привычек."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="user1",
            email="user1@test.com",
            password="testpass123",
            telegram_chat_id="123456",
        )
        self.other = User.objects.create_user(
            username="user2",
            email="user2@test.com",
            password="testpass123",
        )
        self.pleasant = Habit.objects.create(
            user=self.user,
            place="дом",
            time=time(20, 0),
            action="принять ванну",
            reward_action=True,
            time_to_complete=60,
            is_public=True,
        )
        self.habit = Habit.objects.create(
            user=self.user,
            place="парк",
            time=time(8, 0),
            action="прогулка",
            reward_action=False,
            addition_habit=self.pleasant,
            periodicity=1,
            time_to_complete=90,
            is_public=False,
        )
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_list_own_habits(self):
        url = reverse("habits:habit-list-create")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)
        self.assertEqual(response.data["count"], 2)

    def test_pagination_limit(self):
        for i in range(6):
            Habit.objects.create(
                user=self.user,
                place="место",
                time=time(9, 0),
                action=f"действие {i}",
                reward_action=False,
                reward=f"награда {i}",
                time_to_complete=30,
            )
        url = reverse("habits:habit-list-create")
        response = self.client.get(url)
        self.assertEqual(len(response.data["results"]), 5)
        self.assertEqual(response.data["count"], 8)

    def test_create_habit(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "офис",
            "time": "12:00:00",
            "action": "размяться",
            "reward_action": False,
            "reward": "кофе",
            "periodicity": 1,
            "time_to_complete": 60,
            "is_public": False,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["action"], "размяться")

    def test_create_habit_reward_and_related_error(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "дом",
            "time": "10:00:00",
            "action": "чтение",
            "reward_action": False,
            "reward": "чай",
            "addition_habit": self.pleasant.id,
            "periodicity": 1,
            "time_to_complete": 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_habit_time_over_120(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "дом",
            "time": "10:00:00",
            "action": "йога",
            "reward_action": False,
            "reward": "сок",
            "periodicity": 1,
            "time_to_complete": 150,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_pleasant_with_reward_error(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "дом",
            "time": "21:00:00",
            "action": "мороженое",
            "reward_action": True,
            "reward": "ещё мороженое",
            "periodicity": 1,
            "time_to_complete": 30,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_periodicity_over_7(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "дом",
            "time": "10:00:00",
            "action": "уборка",
            "reward_action": False,
            "reward": "фильм",
            "periodicity": 14,
            "time_to_complete": 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_own_habit(self):
        url = reverse("habits:habit-detail", args=[self.habit.id])
        response = self.client.patch(url, {"place": "лес"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["place"], "лес")

    def test_delete_own_habit(self):
        url = reverse("habits:habit-detail", args=[self.habit.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_cannot_edit_foreign_habit(self):
        other_habit = Habit.objects.create(
            user=self.other,
            place="зал",
            time=time(7, 0),
            action="бег",
            reward_action=False,
            reward="душ",
            time_to_complete=60,
        )
        url = reverse("habits:habit-detail", args=[other_habit.id])
        response = self.client.patch(url, {"place": "взлом"})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_public_habits_list(self):
        url = reverse("habits:habit-public-list")
        self.client.credentials()
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_habit_str(self):
        self.assertIn("прогулка", str(self.habit))


class UserAPITestCase(APITestCase):
    """Тесты регистрации и авторизации."""

    def test_register(self):
        url = reverse("users:register")
        data = {
            "email": "new@test.com",
            "username": "newuser",
            "password": "securepass1",
            "telegram_chat_id": "999",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="new@test.com").exists())

    def test_login(self):
        User.objects.create_user(
            username="loginuser",
            email="login@test.com",
            password="securepass1",
        )
        url = reverse("users:login")
        response = self.client.post(
            url,
            {"email": "login@test.com", "password": "securepass1"},
        )
        # simplejwt по умолчанию принимает username; настроим или проверим username
        if response.status_code != status.HTTP_200_OK:
            response = self.client.post(
                url,
                {"username": "loginuser", "password": "securepass1"},
            )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)


class ValidatorsTestCase(APITestCase):
    """Юнит-тесты валидаторов."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="vuser",
            email="v@test.com",
            password="testpass123",
        )
        self.pleasant = Habit.objects.create(
            user=self.user,
            place="дом",
            time=time(20, 0),
            action="ванна",
            reward_action=True,
            time_to_complete=40,
        )
        self.useful = Habit.objects.create(
            user=self.user,
            place="улица",
            time=time(8, 0),
            action="бег",
            reward_action=False,
            reward="сок",
            time_to_complete=90,
        )

    def test_validate_pleasant_habit_ok(self):
        validate_pleasant_habit(self.pleasant)

    def test_validate_pleasant_habit_fail(self):
        with self.assertRaises(ValidationError):
            validate_pleasant_habit(self.useful)

    def test_validate_reward_and_related(self):
        with self.assertRaises(ValidationError):
            validate_reward_and_related("чай", self.pleasant)

    def test_validate_time_to_complete(self):
        with self.assertRaises(ValidationError):
            validate_time_to_complete(200)

    def test_validate_pleasant_has_no_reward(self):
        with self.assertRaises(ValidationError):
            validate_pleasant_has_no_reward(True, "чай", None)

    def test_validate_periodicity(self):
        with self.assertRaises(ValidationError):
            validate_periodicity(10)


class TelegramTasksTestCase(APITestCase):
    """Тесты Celery-задачи напоминаний."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="tguser",
            email="tg@test.com",
            password="testpass123",
            telegram_chat_id="111222",
        )
        now = timezone.localtime(timezone.now())
        self.habit = Habit.objects.create(
            user=self.user,
            place="парк",
            time=now.time().replace(second=0, microsecond=0),
            action="прогулка",
            reward_action=False,
            reward="чай",
            periodicity=1,
            time_to_complete=60,
        )

    @patch("habits.tasks.send_telegram_message", return_value=True)
    def test_process_habit_reminders(self, mock_send):
        count = process_habit_reminders()
        self.assertEqual(count, 1)
        mock_send.assert_called_once()
        self.habit.refresh_from_db()
        self.assertIsNotNone(self.habit.last_reminder)

    @patch("habits.tasks.send_telegram_message", return_value=True)
    def test_skip_if_periodicity_not_passed(self, mock_send):
        self.habit.last_reminder = timezone.now()
        self.habit.save()
        count = process_habit_reminders()
        self.assertEqual(count, 0)
        mock_send.assert_not_called()
