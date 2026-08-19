from django.contrib.auth.models import User
from rest_framework import serializers
from django.contrib.auth import authenticate



class ImageUploadSerializer(serializers.Serializer):
    image = serializers.ImageField(help_text="Выберите изображение для загрузки")

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'password')

    def create(self,data):
        return User.objects.create_user(**data)