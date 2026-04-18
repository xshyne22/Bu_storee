from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('create/<int:product_id>/', views.create_order, name='create'),
    path('my/', views.my_orders, name='my_orders'),
    path('deposit/', views.deposit_wallet, name='deposit'),
]