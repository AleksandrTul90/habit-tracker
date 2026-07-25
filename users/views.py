"""
Представления приложения users.
"""
from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView

from users.serializers import (
    EmailTokenObtainPairSerializer,
    UserRegisterSerializer,
    UserSerializer,
)


class UserRegisterView(generics.CreateAPIView):
    """Регистрация нового пользователя."""

    serializer_class = UserRegisterSerializer
    permission_classes = (AllowAny,)


class UserTokenObtainPairView(TokenObtainPairView):
    """Авторизация: получение JWT access и refresh токенов."""

    serializer_class = EmailTokenObtainPairSerializer
    permission_classes = (AllowAny,)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """Просмотр и обновление профиля текущего пользователя."""

    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user
