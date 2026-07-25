"""
Тесты приложения users.
"""
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class UserModelTestCase(APITestCase):
    """Тесты модели пользователя."""

    def test_user_str(self):
        user = User.objects.create_user(
            username="struser",
            email="str@test.com",
            password="testpass123",
        )
        self.assertEqual(str(user), "str@test.com")


class UserProfileTestCase(APITestCase):
    """Тесты профиля пользователя."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="profileuser",
            email="profile@test.com",
            password="testpass123",
            telegram_chat_id="555",
        )
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_get_profile(self):
        url = reverse("users:profile")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], "profile@test.com")

    def test_update_telegram_chat_id(self):
        url = reverse("users:profile")
        response = self.client.patch(url, {"telegram_chat_id": "777"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.telegram_chat_id, "777")
