from django.db import models

# Create your models here.
# header/models.py
from django.db import models

class HeroSection(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.TextField()
    button_text = models.CharField(max_length=50, default="Shop Now")
    button_link = models.CharField(max_length=200, default="/collections")
    image = models.ImageField(upload_to='hero/')
    is_active = models.BooleanField(default=False, help_text="Only ONE hero can be active")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Hero Section"
        verbose_name_plural = "Hero Sections"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} {'(Active)' if self.is_active else ''}"

    def save(self, *args, **kwargs):
        # Make sure only ONE hero is active
        if self.is_active:
            HeroSection.objects.exclude(pk=self.pk).update(is_active=False)

        # Delete old image when updating
        if self.pk:
            try:
                old_instance = HeroSection.objects.get(pk=self.pk)
                if old_instance.image and old_instance.image != self.image:
                    old_instance.image.delete(save=False)
            except HeroSection.DoesNotExist:
                pass

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.image:
            self.image.delete(save=False)
        super().delete(*args, **kwargs)