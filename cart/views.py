from django.shortcuts import render, get_object_or_404, redirect
from .models import Cart, CartItem, Payment
from food_app.models import Product
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def add_to_cart(request, product_id):
    cart, created = Cart.objects.get_or_create(user=request.user)
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
    cart_item.save()
    return redirect('cart:cart_detail')

@login_required
def cart_detail(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'cart/cart_detail.html', {'cart': cart})

@login_required
def update_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart_item.quantity = max(1, quantity)
        cart_item.save()
    return redirect('cart:cart_detail')

@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    return redirect('cart:cart_detail')

@login_required
def checkout_cart(request):
    cart = get_object_or_404(Cart, user=request.user)
    total_amount = cart.total_price()  # Total cart value

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        # Simulate payment process here (this would be a real payment gateway in production)
        payment = Payment.objects.create(
            user=request.user,
            cart=cart,
            amount=total_amount,
            payment_method=payment_method,
            payment_status='Completed'  # In a real scenario, you would update based on gateway response
        )

        # Clear the cart after successful payment
        cart.cart_items.all().delete()  # Remove all items in the cart

        # Success message
        messages.success(request, 'Payment successful! Your cart has been cleared.')
        
        # Redirect to the payment success page
        return redirect('cart:payment_success', payment_id=payment.id)

    return render(request, 'cart/checkout.html', {'cart': cart, 'total_amount': total_amount})

@login_required
def payment_success(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)
    return render(request, 'cart/payment_success.html', {'payment': payment})

@login_required
def checkout_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')

        # Simulate payment process here
        payment = Payment.objects.create(
            user=request.user,
            product=product,
            amount=product.price,
            payment_method=payment_method,
            payment_status='Completed'
        )

        # Success message
        messages.success(request, 'Payment successful!')

        # Redirect to the payment success page
        return redirect('cart:payment_success', payment_id=payment.id)

    return render(request, 'cart/product_checkout.html', {'product': product})