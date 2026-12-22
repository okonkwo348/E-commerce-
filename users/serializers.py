from rest_framework import serializers
from .models import CustomUser
from drf_spectacular.utils import extend_schema_serializer
@extend_schema_serializer(component_name="CustomUser")

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email']