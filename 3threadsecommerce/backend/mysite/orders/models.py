# orders/models.py → FINAL VERSION (Supports Guest Orders + Shiprocket)

from django.db import models
from django.contrib.auth.models import User
from accounts.models import Product


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('confirmed', 'Confirmed'),        # After Shiprocket success
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    # Allow guest orders → user can be NULL
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,   # Keep order even if user deleted
        null=True,
        blank=True,
        related_name="orders"
    )

    order_number = models.CharField(max_length=50, unique=True)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    grand_total = models.DecimalField(max_digits=12, decimal_places=2)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    estimated_delivery = models.CharField(max_length=50, default="5-7 business days")

    # Full address saved as JSON (from frontend)
    address = models.JSONField()

    # ==================== SHIPROCKET INTEGRATION FIELDS ====================
    shiprocket_order_id = models.PositiveIntegerField(null=True, blank=True)
    shipment_id = models.PositiveIntegerField(null=True, blank=True)
    awb_code = models.CharField(max_length=100, null=True, blank=True)
    courier_name = models.CharField(max_length=100, null=True, blank=True)
    tracking_url = models.URLField(null=True, blank=True)
    # ======================================================================

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Order"
        verbose_name_plural = "Orders"

    def __str__(self):
        return f"Order {self.order_number} - {self.user or 'Guest'}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)  # Don't delete product if ordered
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    size = models.CharField(max_length=20, blank=True)
    color = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f"{self.quantity}x {self.product.name} ({self.size} {self.color})".strip()

    def get_total_price(self):
        return self.quantity * self.price


class ReturnRequest(models.Model):
    REASON_CHOICES = [
        ("defective", "Defective/Damaged"),
        ("wrong_item", "Wrong Item"),
        ("size_issue", "Size/Fit Issue"),
        ("not_liked", "Did Not Like"),
        ("other", "Other"),
    ]

    ACTION_CHOICES = [
        ("replace", "Replace"),
        ("refund", "Refund"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="return_requests")
    order_item = models.ForeignKey(OrderItem, on_delete=models.CASCADE, related_name="return_requests")
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    action_requested = models.CharField(max_length=10, choices=ACTION_CHOICES)
    details = models.TextField(blank=True)

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    admin_note = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Return Request #{self.id} - Order {self.order.order_number}"