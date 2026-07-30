# shiprocket_api/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('check-rates/', views.check_rates),
    path('create-order/', views.create_order),
]