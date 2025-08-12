from django.urls import path
from . import views

app_name = 'Core'

urlpatterns = [
    # path('', views.Home, name='home'),
    path('accounts/register/', views.RegisterView, name='register'),
    path('accounts/login/', views.LoginView, name='login'),
    path('accounts/logout/', views.LogoutView, name='logout'),
    path('accounts/forgot-password/', views.ForgotPassword, name='forgot-password'),
    path('accounts/password-reset-sent/<str:reset_id>/', views.PasswordResetSent, name='password-reset-sent'),
    path('accounts/reset-password/<str:reset_id>/', views.ResetPassword, name='reset-password'),
     path('profile/', views.profile_view, name='profile'),
    path('profile/update/', views.update_profile_view, name='update_profile'),
    path('order/<int:payment_id>/', views.payment_detail_view, name='order_detail'),
]