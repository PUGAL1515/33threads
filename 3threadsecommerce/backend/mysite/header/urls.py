# header/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('api/heroes/', views.heroes_list, name='heroes_list'),  # GET + POST
    path('api/heroes/<int:pk>/', views.hero_detail, name='hero_detail'),  # DELETE
]
