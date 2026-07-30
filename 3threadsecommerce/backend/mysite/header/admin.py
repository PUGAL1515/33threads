from django.contrib import admin

# Register your models here.
# header/admin.py
from django.contrib import admin
from .models import HeroSection

@admin.register(HeroSection)
class HeroSectionAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_active', 'created_at']
    list_editable = ['is_active']
    readonly_fields = ['created_at']

    def save_model(self, request, obj, form, change):
        if obj.is_active:
            HeroSection.objects.exclude(pk=obj.pk).update(is_active=False)
        super().save_model(request, obj, form, change)