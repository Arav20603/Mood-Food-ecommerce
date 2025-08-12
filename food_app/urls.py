from django.urls import path
from . import views

app_name = 'food_app'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('mood/', views.mood_selection, name='mood_selection'),
    path('moods/<int:mood_id>/', views.products_by_mood, name='products_by_mood'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('categories/', views.categories_page, name='categories'),
    path('category/<int:category_id>/', views.products_by_category, name='products_by_category'),
    path('search/', views.search_view, name='search'),
    path('about/', views.about_view, name='about'),
]