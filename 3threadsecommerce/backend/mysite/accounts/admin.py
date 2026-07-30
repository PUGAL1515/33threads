# accounts/admin.py  (or products/admin.py – wherever you keep it)

from django.contrib import admin
from django.utils.html import format_html, mark_safe
from django.db import models
from .models import Product, ProductVariant, Review, Offer, Hero


# ================================================================
# HERO (unchanged)
# ================================================================
admin.site.register(Hero)


# ================================================================
# REVIEW INLINE (for Product page)
# ================================================================
class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    readonly_fields = ('user', 'text', 'rating', 'created_at')
    fields = ('user', 'text', 'rating', 'created_at')
    ordering = ('-created_at',)
    can_delete = False


# ================================================================
# PRODUCT VARIANT INLINE (this is the magic!)
# ================================================================
class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ('color', 'size', 'image', 'image_preview', 'stock', 'sku')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.pk and obj.image:
            return mark_safe(
                f'<img src="{obj.image.url}" style="height: 70px; width: 70px; object-fit: cover; '
                'border-radius: 8px; border: 2px solid #fff; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">'
            )
        return "(No image)"
    image_preview.short_description = "Preview"


# ================================================================
# PRODUCT ADMIN – CLEAN & PROFESSIONAL
# ================================================================
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'price',
        'offer_price',
        'total_stock',
        'variant_count',
        'is_best_seller',
        'best_seller_badge',
        'total_reviews',
        'admin_thumbnail',
    )

    list_editable = ('price', 'offer_price', 'is_best_seller')
    list_filter = ('is_best_seller', 'variants__stock')
    search_fields = ('name', 'id')
    ordering = ('-id',)
    list_per_page = 30
    inlines = [ProductVariantInline, ReviewInline]
    readonly_fields = ('total_stock', 'variant_count', 'total_reviews')

    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'price', 'offer_price')
        }),
        ('Status', {
            'fields': ('is_best_seller', 'is_active'),
        }),
        ('Stats (Read-only)', {
            'fields': ('total_stock', 'variant_count', 'total_reviews'),
            'description': 'Auto-calculated from variants and reviews',
        }),
    )

    # Custom columns
    def best_seller_badge(self, obj):
        if obj.is_best_seller:
            return format_html(
                '<span style="background:#ff4757;color:white;padding:6px 16px;border-radius:30px;'
                'font-weight:bold;font-size:11px;letter-spacing:0.5px;">BEST SELLER</span>'
            )
        return "—"
    best_seller_badge.short_description = "Status"

    def total_stock(self, obj):
        total = obj.variants.aggregate(t=models.Sum('stock'))['t'] or 0
        return format_html(f'<b style="color:#2ed573;">{total}</b>')
    total_stock.short_description = "Total Stock"

    def variant_count(self, obj):
        count = obj.variants.count()
        return format_html(f'<b style="color:#1e90ff;">{count}</b> variants')
    variant_count.short_description = "Variants"

    def total_reviews(self, obj):
        count = obj.reviews.count()
        return format_html(f'<b style="color:#ffa502;">{count}</b> reviews')
    total_reviews.short_description = "Reviews"

    def admin_thumbnail(self, obj):
        first_image = obj.variants.first()
        if first_image and first_image.image:
            return mark_safe(
                f'<img src="{first_image.image.url}" style="height:70px; width:70px; object-fit:cover; '
                'border-radius:10px; box-shadow:0 4px 12px rgba(0,0,0,0.15);">'
            )
        return format_html(
            '<div style="width:70px;height:70px;background:#f1f2f6;border-radius:10px;'
            'display:flex;align-items:center;justify-content:center;color:#636e72;font-size:10px;">'
            'NO IMAGE</div>'
        )
    admin_thumbnail.short_description = "Thumbnail"


# ================================================================
# REVIEW ADMIN (unchanged – still nice)
# ================================================================
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'user', 'rating', 'short_text', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('text', 'product__name', 'user__username')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'user')

    def short_text(self, obj):
        return obj.text[:60] + "..." if len(obj.text) > 60 else obj.text
    short_text.short_description = "Review"


# ================================================================
# OFFER ADMIN (clean & fixed)
# ================================================================
@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'first_time_percent',
        'gt_100_percent',
        'gt_500_percent',
        'gt_1000_percent',
        'gt_2000_percent',
        'updated_at',
    )
    list_editable = (
        'first_time_percent',
        'gt_100_percent',
        'gt_500_percent',
        'gt_1000_percent',
        'gt_2000_percent',
    )

    def has_add_permission(self, request):
        return not Offer.objects.exists()  # Only one offer allowed

    def has_delete_permission(self, request, obj=None):
        return False