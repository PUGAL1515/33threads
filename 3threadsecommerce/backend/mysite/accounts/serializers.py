# accounts/serializers.py
# FULLY UPDATED FOR Product + ProductVariant MODEL

from rest_framework import serializers
from .models import Product, ProductVariant, Review, Offer, Hero


# ==================== PRODUCT VARIANT SERIALIZER ====================
class ProductVariantSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProductVariant
        fields = [
            'id',
            'color',
            'size',
            'stock',
            'sku',
            'image',         # raw file (for admin)
            'image_url'      # full URL (for frontend)
        ]
        read_only_fields = ['image_url']

    def get_image_url(self, obj):
        if obj.image and hasattr(obj.image, 'url'):
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None


# ==================== PRODUCT SERIALIZER (WITH VARIANTS) ====================
class ProductSerializer(serializers.ModelSerializer):
    variants = ProductVariantSerializer(many=True, read_only=True)
    total_stock = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'description',
            'price',
            'offer_price',
            'is_best_seller',
            'is_active',
            'variants',
            'total_stock',
            'review_count',
            'average_rating',
        ]

    def get_total_stock(self, obj):
        return sum(variant.stock for variant in obj.variants.all())

    def get_review_count(self, obj):
        return obj.reviews.count()

    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if not reviews:
            return 0
        return round(sum(r.rating for r in reviews) / len(reviews), 1)


# Optional: Simple Product List Serializer (lighter for collections page)
class ProductListSerializer(serializers.ModelSerializer):
    first_image = serializers.SerializerMethodField()
    total_stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'price', 'offer_price',
            'is_best_seller', 'first_image', 'total_stock'
        ]

    def get_first_image(self, obj):
        first_variant = obj.variants.first()
        if first_variant and first_variant.image:
            request = self.context.get('request')
            return request.build_absolute_uri(first_variant.image.url) if request else first_variant.image.url
        return None

    def get_total_stock(self, obj):
        return sum(v.stock for v in obj.variants.all())


# ==================== REVIEW SERIALIZER ====================
class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source='user.username', read_only=True)
    user_id = serializers.IntegerField(source='user.id', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'user', 'user_id', 'text', 'rating', 'created_at']
        read_only_fields = ['user', 'user_id', 'created_at']

    def validate_rating(self, value):
        if not 1 <= int(value) <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value


# ==================== OFFER SERIALIZER ====================
class OfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offer
        fields = [
            'id',
            'first_time_percent',
            'gt_100_percent',
            'gt_500_percent',
            'gt_1000_percent',
            'gt_2000_percent',
            'updated_at'
        ]


# ==================== HERO SERIALIZER ====================
class HeroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hero
        fields = '__all__'