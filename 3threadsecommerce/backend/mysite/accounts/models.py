from django.db import models


# products/models.py
from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    offer_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_best_seller = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    # Helper to get all available colors
    def get_colors(self):
        return self.variants.values_list('color', flat=True).distinct()


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    
    color = models.CharField(max_length=50)                    # e.g., "Red", "Navy Blue"
    size = models.CharField(max_length=20, blank=True, null=True)  # e.g., "M", "42", "One Size"
    
    # Main image for this color (you can add more images later)
    image = models.ImageField(upload_to='products/%Y/%m/%d/', blank=True)
    
    # You can have extra images per color if you want
    # extra_images = models.ManyToManyField('ProductImage', blank=True)

    stock = models.PositiveIntegerField(default=0)
    sku = models.CharField(max_length=100, unique=True, blank=True)  # optional

    def __str__(self):
        if self.size:
            return f"{self.product.name} - {self.color} - {self.size}"
        return f"{self.product.name} - {self.color}"

    class Meta:
        unique_together = ('product', 'color', 'size')  # Prevent duplicates
        ordering = ['color', 'size']


from django.contrib.auth.models import User

class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')  # 👈 ADD THIS
    text = models.TextField()
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} - {self.rating} stars by {self.user.username}"


# accounts/models.py
from django.db import models

class Offer(models.Model):
    # 5 independent tiers
    first_time_percent   = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                               help_text="Discount for a user's very first order")
    gt_100_percent       = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                               help_text="> ₹100")
    gt_500_percent       = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                               help_text="> ₹500")
    gt_1000_percent      = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                               help_text="> ₹1 000")
    gt_2000_percent      = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                               help_text="> ₹2 000")

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Offers (global tiers)"

    def __str__(self):
        return "Global tiered offers"
    
    from django.db import models

class Hero(models.Model):
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to='hero/')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
