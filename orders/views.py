from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from decimal import Decimal
from .models import Order
from products.models import Product

@login_required
def create_order(request, product_id):
    product = get_object_or_404(Product, pk=product_id, status='active')
    
    if product.seller == request.user:
        messages.error(request, 'Нельзя купить свой товар')
        return redirect('products:detail', pk=product_id)
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        total = product.price * quantity
        
        if request.user.balance >= total:
            order = Order.objects.create(
                buyer=request.user,
                product=product,
                quantity=quantity,
                total_price=total,
                status='paid'
            )

            request.user.balance -= total
            request.user.save()

            product.seller.balance += total
            product.seller.save()

            product.status = 'sold'
            product.save()
            
            messages.success(request, f'Товар куплен! Заказ #{order.id}')
            return redirect('orders:my_orders')
        else:
            messages.error(request, f'Недостаточно средств. Пополните баланс')
    
    return render(request, 'orders/confirm_order.html', {'product': product})

@login_required
def my_orders(request):
    orders = Order.objects.filter(buyer=request.user).select_related('product')
    return render(request, 'orders/my_orders.html', {'orders': orders})

@login_required
def deposit_wallet(request):
    if request.method == 'POST':
        amount = Decimal(request.POST.get('amount', 0))
        if amount > 0:
            request.user.balance += amount
            request.user.save()
            messages.success(request, f'Кошелек пополнен на {amount} ₽')
        else:
            messages.error(request, 'Введите корректную сумму')
        return redirect('users:profile')
    return redirect('users:profile')