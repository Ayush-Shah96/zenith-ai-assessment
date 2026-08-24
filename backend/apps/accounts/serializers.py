from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class ZenithTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        employee = getattr(user, "employee_profile", None)
        token["role"] = getattr(employee, "role", "ADMIN" if user.is_superuser else "SALES")
        token["name"] = getattr(employee, "full_name", user.get_full_name() or user.username)
        return token

class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "full_name", "role"]

    def get_role(self, obj):
        employee = getattr(obj, "employee_profile", None)
        return getattr(employee, "role", "ADMIN" if obj.is_superuser else "SALES")

    def get_full_name(self, obj):
        employee = getattr(obj, "employee_profile", None)
        return getattr(employee, "full_name", obj.get_full_name() or obj.username)
