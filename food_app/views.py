from django.shortcuts import render, get_object_or_404
from .models import Mood, Product, Category
from django.db.models import Q
from django.http import JsonResponse

# Create your views here.
def home_view(request):
    categories = Category.objects.prefetch_related('categories')
    return render(request, 'food_app/home.html', {'categories': categories})

def mood_selection(request):
    moods = Mood.objects.all()
    return render(request, 'food_app/mood_selection.html', {'moods': moods})

def products_by_mood(request, mood_id):
    mood = get_object_or_404(Mood, id=mood_id)
    
    categories = Category.objects.all()
    products = Product.objects.filter(mood=mood)

    return render(request, 'food_app/products_based_on_mood.html', {
        'mood': mood,
        'categories': categories,
        'products': products,
    })


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    related_products = Product.objects.filter(category=product.category).exclude(id=product_id)[:10]
    return render(request, 'food_app/product_detail.html', {
        'product': product,
        'related_products': related_products
    })

def categories_page(request):
    categories = Category.objects.all()  # Fetch all categories
    return render(request, 'food_app/categories.html', {'categories': categories})

def products_by_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    moods = Mood.objects.all()
    products_by_mood = {}

    # Group products by mood within the category
    for mood in moods:
        products_in_mood = Product.objects.filter(category=category, mood=mood)
        if products_in_mood.exists():  # Only include moods with products
            products_by_mood[mood] = products_in_mood

    return render(request, 'food_app/products_based_on_category.html', {
        'category': category,
        'products_by_mood': products_by_mood,
    })


def search_view(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(Q(name__icontains=query) | Q(description__icontains=query))
    categories = Category.objects.filter(name__icontains=query)

    product_data = [{
        'id': product.id,
        'name': product.name,
        'image': product.image.url if product.image else '',
    } for product in products]

    category_data = [{
        'id': category.id,
        'name': category.name,
        'image': category.image.url if category.image else '',
    } for category in categories]

    return JsonResponse({
        'products': product_data,
        'categories': category_data,
    })

def about_view(request):
    return render(request, 'food_app/about.html')