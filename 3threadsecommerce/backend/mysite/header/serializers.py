# header/serializers.py
from rest_framework import serializers
from .models import HeroSection

class HeroSectionSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(max_length=None, use_url=True)

    class Meta:
        model = HeroSection
        fields = ['id', 'title', 'subtitle', 'button_text', 'button_link', 'image']  # ADD 'id' HERE!
        # OR use: fields = '__all__'  # This also works