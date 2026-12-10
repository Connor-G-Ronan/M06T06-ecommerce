"""Views for the eCommerce application."""

import secrets
from datetime import timedelta
from functools import wraps
from hashlib import sha1

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, User
from django.contrib import messages
from django.core.mail import EmailMessage
from django.utils import timezone
from django.db import transaction
from django.urls import reverse
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authentication import BasicAuthentication
from rest_framework.permissions import IsAuthenticated

from .models import Store, Product, Order, OrderItem, Review, ResetToken
from .forms import UserRegisterForm, ProductForm, StoreForm, ReviewForm
from .serializers import StoreSerializer, ProductSerializer
from functions.reddit import get_reddit_posts


def vendor_required(view_func):
    """Only allow access to users in the 'Vendor' group."""
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not request.user.groups.filter(name='Vendor').exists():
            messages.error(request, 'Vendor access only.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped


def buyer_required(view_func):
    """Only allow access to users in the 'Buyer' group."""
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not request.user.groups.filter(name='Buyer').exists():
            messages.error(request, 'Buyer access only.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped


# ==========================================
# AUTHENTICATION VIEWS
# ==========================================

def register(request):
    """Handle user registration and assign to a group."""
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            account_type = form.cleaned_data.get('account_type')
            group, _ = Group.objects.get_or_create(name=account_type)
            user.groups.add(group)
            login(request, user)
            messages.success(request, f'Account created for {user.username} as a {account_type}!')
            return redirect('home')
    else:
        form = UserRegisterForm()
    return render(request, 'store/register.html', {'form': form})


def user_login(request):
    """Handle user login."""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'store/login.html')


def user_logout(request):
    """Log out the user (POST only)."""
    if request.method == 'POST':
        logout(request)
        return redirect('login')
    return redirect('home')


# ==========================================
# VENDOR VIEWS
# ==========================================

@vendor_required
def vendor_dashboard(request):
    """Dashboard for vendors to see their stores and products."""
    stores = Store.objects.filter(owner=request.user)
    products = Product.objects.filter(store__owner=request.user)
    return render(request, 'store/vendor_dashboard.html', {'stores': stores, 'products': products})


@vendor_required
def add_store(request):
    """Create a new store."""
    if request.method == 'POST':
        form = StoreForm(request.POST)
        if form.is_valid():
            store = form.save(commit=False)
            store.owner = request.user
            store.save()
            messages.success(request, 'Store created successfully!')
            return redirect('vendor_dashboard')
    else:
        form = StoreForm()
    return render(request, 'store/form.html', {'form': form, 'title': 'Create Store'})


@vendor_required
def update_store(request, pk):
    """Update a store owned by the current vendor."""
    store = get_object_or_404(Store, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = StoreForm(request.POST, instance=store)
        if form.is_valid():
            form.save()
            messages.success(request, 'Store updated!')
            return redirect('vendor_dashboard')
    else:
        form = StoreForm(instance=store)
    return render(request, 'store/form.html', {'form': form, 'title': 'Edit Store'})


@vendor_required
def delete_store(request, pk):
    """Delete a store owned by the current vendor."""
    store = get_object_or_404(Store, pk=pk, owner=request.user)
    if request.method == 'POST':
        store.delete()
        messages.success(request, 'Store deleted.')
        return redirect('vendor_dashboard')
    return render(request, 'store/confirm_delete.html', {'object': store, 'type': 'Store'})


@vendor_required
def add_product(request):
    """Add a product to one of the vendor's stores."""
    if request.method == 'POST':
        form = ProductForm(request.POST, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully!')
            return redirect('vendor_dashboard')
    else:
        form = ProductForm(user=request.user)
    return render(request, 'store/form.html', {'form': form, 'title': 'Add Product'})


@vendor_required
def update_product(request, pk):
    """Update a product owned by the current vendor."""
    product = get_object_or_404(Product, pk=pk, store__owner=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated!')
            return redirect('vendor_dashboard')
    else:
        form = ProductForm(instance=product, user=request.user)
    return render(request, 'store/form.html', {'form': form, 'title': 'Edit Product'})


@vendor_required
def delete_product(request, pk):
    """Delete a product owned by the current vendor."""
    product = get_object_or_404(Product, pk=pk, store__owner=request.user)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted.')
        return redirect('vendor_dashboard')
    return render(request, 'store/confirm_delete.html', {'object': product, 'type': 'Product'})


# ==========================================
# BUYER VIEWS
# ==========================================

def home(request):
    """Display all stores on the storefront."""
    stores = Store.objects.all()
    return render(request, 'store/home.html', {'stores': stores})


def store_detail(request, pk):
    """Display a specific store and its products."""
    store = get_object_or_404(Store, pk=pk)
    products = Product.objects.filter(store=store)
    return render(request, 'store/store_detail.html', {'store': store, 'products': products})


def add_to_cart(request, product_id):
    """Add a product to the session cart."""
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        cart = request.session.get('cart', {})
        cart[str(product.id)] = cart.get(str(product.id), 0) + 1
        request.session['cart'] = cart
        messages.success(request, f'Added {product.name} to cart.')
        return redirect('store_detail', pk=product.store.pk)
    return redirect('home')


def view_cart(request):
    """Display items in the session cart."""
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    for prod_id, qty in list(cart.items()):
        product = Product.objects.filter(id=prod_id).first()
        if product is None:
            del cart[prod_id]
            continue
        subtotal = product.price * qty
        total += subtotal
        cart_items.append({'product': product, 'qty': qty, 'subtotal': subtotal})
    request.session['cart'] = cart
    return render(request, 'store/cart.html', {'cart_items': cart_items, 'total': total})


@login_required
def checkout(request):
    """Process the order, decrement stock, and email an invoice."""
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, 'Your cart is empty.')
        return redirect('home')

    try:
        with transaction.atomic():
            total = 0
            order_items = []
            for prod_id, qty in cart.items():
                product = get_object_or_404(Product, id=prod_id)
                if product.stock < qty:
                    messages.error(request, f'Not enough stock for {product.name}.')
                    return redirect('view_cart')
                product.stock -= qty
                product.save()
                subtotal = product.price * qty
                total += subtotal
                order_items.append((product, qty, subtotal))

            order = Order.objects.create(buyer=request.user, total_price=total)
            for product, qty, subtotal in order_items:
                OrderItem.objects.create(
                    order=order, product=product, product_name=product.name,
                    quantity=qty, price=subtotal,
                )
    except Exception:
        messages.error(request, 'Checkout failed. Please try again.')
        return redirect('view_cart')

    try:
        email = EmailMessage(
            'Your Store Invoice',
            f'Thank you for your purchase, {request.user.username}.\nYour total is: R{total}',
            'noreply@mystore.com', [request.user.email],
        )
        email.send()
    except Exception:
        pass

    request.session['cart'] = {}
    messages.success(request, 'Checkout complete! Invoice sent.')
    return redirect('home')


@buyer_required
def leave_review(request, product_id):
    """Allow a buyer to leave a review on a product."""
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.buyer = request.user
            if OrderItem.objects.filter(order__buyer=request.user, product=product).exists():
                review.is_verified = True
            review.save()
            messages.success(request, 'Review submitted!')
            return redirect('store_detail', pk=product.store.pk)
    else:
        form = ReviewForm()
    return render(request, 'store/review.html', {'form': form, 'product': product})


# ==========================================
# PASSWORD RESET VIEWS
# ==========================================

def request_password_reset(request):
    """Generate a token and email a reset link."""
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            token = secrets.token_hex(8)
            expiry = timezone.now() + timedelta(minutes=15)
            ResetToken.objects.create(user=user, token=sha1(token.encode()).hexdigest(), expiry_date=expiry)
            url = request.build_absolute_uri(reverse('reset_password', args=[token]))
            try:
                email_msg = EmailMessage(
                    'Password Reset Request',
                    f'Click here to reset your password: {url}',
                    'noreply@mystore.com', [email],
                )
                email_msg.send()
            except Exception:
                messages.error(request, 'Email could not be sent.')
                return redirect('login')
            messages.success(request, 'Reset link sent! Check your terminal.')
            return redirect('login')
        except User.DoesNotExist:
            messages.error(request, 'No account with that email exists.')
    return render(request, 'store/reset_request.html')


def reset_user_password(request, token):
    """Validate the token and allow password change."""
    hashed = sha1(token.encode()).hexdigest()
    try:
        reset_token = ResetToken.objects.get(token=hashed, used=False)
        if reset_token.expiry_date < timezone.now():
            reset_token.delete()
            messages.error(request, 'Token expired.')
            return redirect('login')

        if request.method == 'POST':
            new_pass = request.POST.get('password')
            confirm = request.POST.get('password_conf')
            if new_pass != confirm:
                messages.error(request, 'Passwords do not match.')
                return render(request, 'store/reset_password.html')
            try:
                validate_password(new_pass, reset_token.user)
            except ValidationError as e:
                messages.error(request, ' '.join(e.messages))
                return render(request, 'store/reset_password.html')
            reset_token.user.set_password(new_pass)
            reset_token.user.save()
            reset_token.used = True
            reset_token.save()
            messages.success(request, 'Password updated.')
            return redirect('login')
    except ResetToken.DoesNotExist:
        messages.error(request, 'Invalid or used token.')
        return redirect('login')
    return render(request, 'store/reset_password.html')


# ==========================================
# API VIEWS
# ==========================================

@api_view(['GET'])
def api_get_stores(request):
    """API endpoint to list all stores."""
    serializer = StoreSerializer(Store.objects.all(), many=True)
    return Response(serializer.data)


@api_view(['GET'])
def api_get_products(request):
    """API endpoint to list all products."""
    serializer = ProductSerializer(Product.objects.all(), many=True)
    return Response(serializer.data)


@api_view(['POST'])
@authentication_classes([BasicAuthentication])
@permission_classes([IsAuthenticated])
def api_add_store(request):
    """API endpoint to create a store (requires authentication)."""
    serializer = StoreSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ==========================================
# THIRD-PARTY API
# ==========================================

def reddit_feed(request):
    """View to display Reddit posts from r/python."""
    posts = get_reddit_posts('python')
    return render(request, 'store/reddit_feed.html', {'posts': posts})
