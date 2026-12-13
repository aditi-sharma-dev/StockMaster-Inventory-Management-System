from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category,Product,StockTransaction
from django.shortcuts import get_object_or_404
from django.db.models import Q,Sum
from decimal import Decimal, InvalidOperation
from django.db import models
from django.core.paginator import Paginator
from django.db.models import ProtectedError
from django.db import transaction
# Create your views here.

@login_required
def dashboard_view(request):

    total_products = Product.objects.count()

    total_categories = Category.objects.count()

    available_stock = Product.objects.aggregate(
        total=Sum('quantity')
    )['total'] or 0

    low_stock_count = Product.objects.filter(
        quantity__lte=models.F('min_stock')
    ).count()

    recent_transactions = StockTransaction.objects.select_related(
        'product'
    ).order_by('-created_at')[:5]

    low_stock_products = Product.objects.filter(
        quantity__lte=models.F('min_stock')
    ).select_related('category').order_by('quantity')[:5]

    context = {
        'total_products': total_products,
        'total_categories': total_categories,
        'available_stock': available_stock,
        'low_stock_count': low_stock_count,
        'recent_transactions': recent_transactions,
        'low_stock_products': low_stock_products,
    }

    return render(request, 'dashboard.html', context)
@login_required
def category_list_view(request):
    search=request.GET.get('search')
    
    categories=Category.objects.all().order_by('-created_at')
    if search:
       categories = categories.filter(
        Q(name__icontains=search) |
        Q(description__icontains=search)
    )
    
    return render(request,'categories.html',{'categories':categories,'search':search})

@login_required
def category_add_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if not name:
            messages.error(request, 'Category name is required!')
            return redirect('category_add')

        if Category.objects.filter(name__iexact=name).exists():
            messages.error(request, 'Category with this name already exists!')
            return redirect('category_add')

        Category.objects.create(
            name=name,
            description=description
        )

        messages.success(request, 'Category added successfully!')
        return redirect('category_list')

    return render(request, 'category_form.html')


@login_required
def category_edit_view(request, id):
    category = get_object_or_404(Category, id=id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if not name:
            messages.error(request, 'Category name is required!')
            return redirect('category_edit', id=id)

        if Category.objects.filter(
            name__iexact=name
        ).exclude(id=id).exists():
            messages.error(request, 'Category with this name already exists!')
            return redirect('category_edit', id=id)

        category.name = name
        category.description = description
        category.save()

        messages.success(request, 'Category updated successfully!')
        return redirect('category_list')

    return render(request, 'category_form.html', {
        'category': category
    })

@login_required
def category_delete_view(request, id):
    category = get_object_or_404(Category, id=id)

    if request.method == 'POST':
        try:
            category.delete()
            messages.success(request, 'Category deleted successfully!')
        except ProtectedError:
            messages.error(
                request,
                'This category cannot be deleted because products are linked to it.'
            )

        return redirect('category_list')

    return render(request, 'delete_confirm.html', {
        'category': category
    })


@login_required
def product_list_view(request):
    search = request.GET.get('search', '')
    selected_category = request.GET.get('category', '')

    products = Product.objects.select_related(
        'category'
    ).all().order_by('-created_at')

    categories = Category.objects.all().order_by('-created_at')

    # Product Search
    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    # Category Filter
    if selected_category:
        products = products.filter(category_id=selected_category)

    # Pagination
    paginator = Paginator(products, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    return render(request, 'products.html', {
        'products': page_obj,
        'page_obj': page_obj,
        'categories': categories,
        'search': search,
        'selected_category': selected_category
    })

@login_required
def product_add_view(request):
    categories=Category.objects.all().order_by('-created_at')
    if request.method=='POST':
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        price = request.POST.get('price')
        quantity = request.POST.get('quantity')
        min_stock = request.POST.get('min_stock')
        description = request.POST.get('description')
        
        if not all([name, category_id, price, quantity, min_stock]):
            messages.error(request,'All fields are requried')
            return redirect('product_add')
        try:
            category=Category.objects.get(id=category_id)
            price=Decimal(price)
            quantity=int(quantity)
            min_stock=int(min_stock)
            if price < 0 or quantity < 0 or min_stock < 0:
                raise ValueError
        except(Category.DoesNotExist,ValueError,InvalidOperation):
            messages.error(request,'Plz enter valid data')
            return redirect('product_add')
        
        Product.objects.create(
             name=name,
            category=category,
            price=price,
            quantity=quantity,
            min_stock=min_stock,
            description=description
        )
        messages.success(request,'Product added successfully')
        return redirect('product_list')
    return render(request, 'product_form.html', {
    'categories': categories
})

@login_required
def product_edit_view(request, id):
    product = get_object_or_404(Product, id=id)
    categories = Category.objects.all().order_by('name')

    if request.method == 'POST':
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        price = request.POST.get('price')
        quantity = request.POST.get('quantity')
        min_stock = request.POST.get('min_stock')
        description = request.POST.get('description')

        if not all([name, category_id, price, quantity, min_stock]):
            messages.error(request, 'All fields are required!')
            return redirect('product_edit', id=id)

        try:
            category = Category.objects.get(id=category_id)
            price = Decimal(price)
            quantity = int(quantity)
            min_stock = int(min_stock)

            if price < 0 or quantity < 0 or min_stock < 0:
                raise ValueError

            with transaction.atomic():
                old_quantity = product.quantity
                quantity_difference = quantity - old_quantity

                product.name = name
                product.category = category
                product.price = price
                product.quantity = quantity
                product.min_stock = min_stock
                product.description = description
                product.save()

                if quantity_difference != 0:
                    StockTransaction.objects.create(
                        product=product,
                        transaction_type='IN' if quantity_difference > 0 else 'OUT',
                        quantity=abs(quantity_difference),
                        note='Stock adjusted during product update'
                    )

        except (Category.DoesNotExist, ValueError, InvalidOperation):
            messages.error(request, 'Please enter valid data!')
            return redirect('product_edit', id=id)

        messages.success(request, 'Product updated successfully!')
        return redirect('product_list')

    return render(request, 'product_form.html', {
        'product': product,
        'categories': categories
    })


@login_required
def product_detail_view(request, id):
    product=get_object_or_404(Product.objects.select_related('category'),id=id)
    return render(request, 'product_detail.html', {
    'product': product
})   
@login_required
def product_delete_view(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        try:
            product.delete()
            messages.success(request, 'Product deleted successfully!')
        except ProtectedError:
            messages.error(
                request,
                'This product cannot be deleted because stock transactions are linked to it.'
            )

        return redirect('product_list')

    return render(request, 'delete_confirm.html', {
        'product': product
    })
@login_required
def stock_in_view(request):
    products = Product.objects.all().order_by('name')

    if request.method == 'POST':
        product_id = request.POST.get('product')
        quantity = request.POST.get('quantity')
        note = request.POST.get('note')

        if not product_id or not quantity:
            messages.error(request, 'Please fill all required fields!')
            return redirect('stock_in')

        try:
            quantity = int(quantity)

            if quantity <= 0:
                raise ValueError

            with transaction.atomic():
                product = Product.objects.select_for_update().get(id=product_id)

                product.quantity += quantity
                product.save(update_fields=['quantity'])

                StockTransaction.objects.create(
                    product=product,
                    transaction_type='IN',
                    quantity=quantity,
                    note=note
                )

        except (Product.DoesNotExist, ValueError):
            messages.error(request, 'Please enter valid data!')
            return redirect('stock_in')

        messages.success(request, 'Stock added successfully!')
        return redirect('stock_in')

    return render(request, 'stock_in.html', {
        'products': products
    })    

@login_required
def stock_out_view(request):
    products = Product.objects.all().order_by('name')

    if request.method == 'POST':
        product_id = request.POST.get('product')
        quantity = request.POST.get('quantity')
        note = request.POST.get('note')

        if not product_id or not quantity:
            messages.error(request, 'Please fill all required fields!')
            return redirect('stock_out')

        try:
            quantity = int(quantity)

            if quantity <= 0:
                raise ValueError

            with transaction.atomic():
                product = Product.objects.select_for_update().get(id=product_id)

                if quantity > product.quantity:
                    messages.error(
                        request,
                        'Not enough stock available!'
                    )
                    return redirect('stock_out')

                product.quantity -= quantity
                product.save(update_fields=['quantity'])

                StockTransaction.objects.create(
                    product=product,
                    transaction_type='OUT',
                    quantity=quantity,
                    note=note
                )

        except (Product.DoesNotExist, ValueError):
            messages.error(request, 'Please enter valid data!')
            return redirect('stock_out')

        messages.success(request, 'Stock removed successfully!')
        return redirect('stock_out')

    return render(request, 'stock_out.html', {
        'products': products
    })


@login_required
def transaction_list_view(request):

    search = request.GET.get('search', '')
    selected_type = request.GET.get('type', '')
    selected_date = request.GET.get('date', '')

    transactions = StockTransaction.objects.select_related(
        'product'
    ).all().order_by('-created_at')

    # Product Search
    if search:
        transactions = transactions.filter(
            product__name__icontains=search
        )

    # Transaction Type Filter
    if selected_type in ['IN', 'OUT']:
        transactions = transactions.filter(
            transaction_type=selected_type
        )

    # Date Filter
    if selected_date:
        transactions = transactions.filter(
            created_at__date=selected_date
        )

    # Pagination
    paginator = Paginator(transactions, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    return render(request, 'transactions.html', {
        'transactions': page_obj,
        'page_obj': page_obj,
        'search': search,
        'selected_type': selected_type,
        'selected_date': selected_date
    })
