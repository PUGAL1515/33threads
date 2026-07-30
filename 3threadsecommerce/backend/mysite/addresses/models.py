from django.db import models

# Create your models here.
# addresses/models.py
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    house = models.CharField(max_length=200)
    road = models.CharField(max_length=200)
    pincode = models.CharField(max_length=10)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    nearby = models.CharField(max_length=200, blank=True)
    instructions = models.TextField(blank=True)
    
    type = models.CharField(max_length=20, default="House")  # House, Apartment, etc.
    weekend_saturday = models.BooleanField(default=True)
    weekend_sunday = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Addresses"

    def __str__(self):
        return f"{self.name} - {self.city}"