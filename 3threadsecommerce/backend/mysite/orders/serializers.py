# orders/serializers.py
from rest_framework import serializers
from .models import Order, OrderItem
from accounts.models import Product  # Import Product


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_image = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['product_name', 'product_image', 'quantity', 'price', 'size', 'color']

    def get_product_image(self, obj):
        """
        Safely extract the first product image from images JSON field.
        Handles missing images or invalid structure.
        """
        images = getattr(obj.product, 'images', None)
        if isinstance(images, dict):
            for color, img_list in images.items():
                if isinstance(img_list, list) and len(img_list) > 0:
                    url = img_list[0]
                    request = self.context.get('request')
                    if request and url.startswith('/media'):
                        return request.build_absolute_uri(url)
                    return f"http://127.0.0.1:8000{url}"
        # fallback image
        return "https://placehold.co/40x40/cccccc/999999?text=No+Image"


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'order_number',
            'username',
            'total',
            'discount_amount',
            'delivery_fee',
            'grand_total',
            'status',
            'created_at',
            'estimated_delivery',
            'address',
            'items',
        ]
# orders/serializers.py
# orders/serializers.py
from rest_framework import serializers
from .models import Order, OrderItem, ReturnRequest
from accounts.models import Product

class ReturnRequestSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    product_name = serializers.CharField(source='order_item.product.name', read_only=True)
    size = serializers.CharField(source='order_item.size', read_only=True)
    color = serializers.CharField(source='order_item.color', read_only=True)

    class Meta:
        model = ReturnRequest
        fields = [
            'id',
            'order_number',
            'username',
            'product_name',
            'size',
            'color',
            'reason',
            'action_requested',
            'details',
            'status',
            'admin_note',
            'created_at',
        ]

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_image = serializers.SerializerMethodField()
    return_requests = ReturnRequestSerializer(many=True, read_only=True)  # ADD THIS

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product_name', 'product_image', 'quantity', 'price',
            'size', 'color', 'return_requests'
        ]

    def get_product_image(self, obj):
        images = getattr(obj.product, 'images', None)
        if isinstance(images, dict):
            for img_list in images.values():
                if isinstance(img_list, list) and len(img_list) > 0:
                    url = img_list[0]
                    request = self.context.get('request')
                    if request and url.startswith('/media'):
                        return request.build_absolute_uri(url)
                    return f"http://127.0.0.1:8000{url}"
        return "https://placehold.co/40x40/cccccc/999999?text=No+Image"

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'username', 'total', 'discount_amount',
            'delivery_fee', 'grand_total', 'status', 'created_at',
            'estimated_delivery', 'address', 'items'
        ]