# addresses/urls.py
from django.urls import path
from .views import AddressListCreateView, AddressDetailView

urlpatterns = [
    path('api/addresses/', AddressListCreateView.as_view(), name='address-list-create'),
    path('api/addresses/<int:pk>/', AddressDetailView.as_view(), name='address-detail'),
]