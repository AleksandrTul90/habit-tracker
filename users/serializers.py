"""
Сериализаторы приложения users.
"""
from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class UserRegisterSerializer(serializers.ModelSerializer):
    """Сериализатор регистрации пользователя."""

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "username",
            "password",
            "telegram_chat_id",
        )

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор профиля пользователя."""

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "username",
            "telegram_chat_id",
            "first_name",
            "last_name",
        )
        read_only_fields = ("id", "email")


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Получение пары токенов по email и паролю."""

    username_field = User.USERNAME_FIELD
