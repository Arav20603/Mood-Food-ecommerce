from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('detail/', views.cart_detail, name='cart_detail'),
    path('update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/cart/', views.checkout_cart, name='checkout_cart'),
    path('checkout/product/<int:product_id>/', views.checkout_product, name='checkout_product'),
    path('payment/success/<int:payment_id>/', views.payment_success, name='payment_success'),
]
