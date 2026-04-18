from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Product
from .forms import ProductForm
from orders.models import Order

def product_list(request):
    query = request.GET.get('q')
    products = Product.objects.filter(status='active')
    
    if query:
        products = products.filter(Q(title__icontains=query) | Q(description__icontains=query))
    
    return render(request, 'products/product_list.html', {'products': products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'products/product_detail.html', {'product': product})

@login_required
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            messages.success(request, 'Товар создан!')
            return redirect('products:detail', pk=product.pk)
    else:
        form = ProductForm()
    return render(request, 'products/product_form.html', {'form': form, 'title': 'Создать товар'})

@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.seller != request.user:
        messages.error(request, 'Нет прав для редактирования')
        return redirect('products:detail', pk=pk)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Товар обновлен!')
            return redirect('products:detail', pk=pk)
    else:
        form = ProductForm(instance=product)
    return render(request, 'products/product_form.html', {'form': form, 'title': 'Редактировать товар'})

@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.seller == request.user:
        product.delete()
        messages.success(request, 'Товар удален')
    return redirect('index')

def home(request):
    products = Product.objects.filter(status='active')[:6]
    return render(request, 'index.html', {'products': products})