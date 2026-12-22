from rest_framework import serializers
from .models import Order


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['id', 'product', 'amount', 'currency', 'is_paid', 'created_at']
        read_only_fields = fields
