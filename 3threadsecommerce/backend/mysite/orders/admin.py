# orders/admin.py
from django.contrib import admin
from .models import Order, OrderItem, ReturnRequest


# === ORDER ADMIN ===
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'grand_total', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('order_number', 'user__username', 'user__email')
    readonly_fields = ('order_number', 'created_at', 'updated_at')

    fieldsets = (
        ('Order Info', {
            'fields': ('order_number', 'user', 'status', 'created_at', 'updated_at')
        }),
        ('Pricing', {
            'fields': ('total', 'discount_amount', 'delivery_fee', 'grand_total')
        }),
        ('Delivery', {
            'fields': ('address', 'estimated_delivery')
        }),
    )

    def has_change_permission(self, request, obj=None):
        return True

    def has_delete_permission(self, request, obj=None):
        return True


# === ORDER ITEM ADMIN ===
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'price', 'size', 'color')
    list_filter = ('order__status',)
    search_fields = ('order__order_number', 'product__name')


# === RETURN REQUEST ADMIN ===
@admin.register(ReturnRequest)
class ReturnRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'user', 'reason', 'action_requested', 'status', 'created_at']
    list_filter = ['status', 'action_requested', 'reason', 'created_at']
    search_fields = ['order__order_number', 'user__email', 'user__username']
    readonly_fields = ['order', 'user', 'reason', 'action_requested', 'details', 'created_at']

    fieldsets = (
        ('Return Request Info', {
            'fields': ('order', 'user', 'reason', 'action_requested', 'details')
        }),
        ('Admin Actions', {
            'fields': ('status', 'admin_note'),
        }),
    )

    def has_add_permission(self, request):
        return False  # Only via API