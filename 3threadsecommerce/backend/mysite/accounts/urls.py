# accounts/urls.py  ← FINAL 100% WORKING VERSION

from django.urls import path
from . import views

urlpatterns = [
    # ==================== HTML VIEWS ====================
    path('', views.home_view, name='home'),
    path('collections/', views.collections_view, name='collections'),
    path('addproduct/', views.addproduct_view, name='addproduct'),
    
    # ==================== AUTH ====================
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # ==================== API ENDPOINTS ====================
    path('api/products/', views.api_product_list, name='api_product_list'),
    
    # THIS IS THE ONLY LINE THAT MATTERS FOR EDITING
    path('api/products/<int:pk>/', views.api_update_delete_product, name='api_product_detail'),
    
    path('api/create-product/', views.api_create_product, name='api_create_product'),
    
    path('api/variant/<int:pk>/', views.api_variant_detail, name='api_variant_detail'),
    
    path('api/search/', views.search_products, name='search_products'),
    path('api/best-sellers/', views.best_sellers_api, name='best_sellers_api'),
    
    # Reviews
    path('api/reviews/<int:pk>/', views.api_reviews, name='api_reviews'),
    path('api/reviews/', views.api_all_reviews, name='api_all_reviews'),
    path('api/review/delete/<int:pk>/', views.api_delete_review, name='api_delete_review'),
    
    # Auth API
    path('api/register/', views.register_user, name='register'),
    path('api/login/', views.login_user, name='login_api'),
    path('api/profile/', views.user_profile, name='user_profile'),
    path('api/admin-login/', views.admin_login, name='admin_login'),

    # Offer
    path('api/offer/', views.OfferGetView.as_view(), name='offer_get'),
    path('api/offer/set/', views.OfferSetView.as_view(), name='offer_set'),
]