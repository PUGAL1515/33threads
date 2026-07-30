# orders/urls.py → FINAL VERSION (DEC 2025)

from django.urls import path
from . import views

urlpatterns = [
    # Order Creation & User
    path('create/', views.create_order, name='create_order'),
    path('user/', views.user_orders, name='user_orders'),
    path('<int:order_id>/', views.order_detail, name='order_detail'),
    path('<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),

    # Item-Level Return Request
    path('<int:order_id>/items/<int:item_id>/return/', 
         views.create_return_request, 
         name='item-return-request'),

    # Tracking
    path('track/', views.track_order, name='track_order'),

    # Admin Panel
    path('admin/', views.admin_orders, name='admin_orders'),
    path('admin/<int:order_id>/status/', views.update_order_status, name='update_status'),
    path('admin/returns/', views.admin_return_list, name='admin_returns'),
    path('admin/returns/<int:pk>/', views.admin_return_update, name='admin_return_update'),


    path("payment/create-order/", views.create_razorpay_order),
    path("payment/verify/", views.verify_razorpay_payment),
]