# addresses/serializers.py
from rest_framework import serializers
from .models import Address

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            'id', 'name', 'phone', 'house', 'road', 'pincode',
            'city', 'state', 'nearby', 'instructions',
            'type', 'weekend_saturday', 'weekend_sunday',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']