"""URL patterns for the store app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    path('cart/', views.view_cart, name='view_cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('review/<int:product_id>/', views.leave_review, name='leave_review'),

    path('store/<int:pk>/', views.store_detail, name='store_detail'),

    path('vendor/', views.vendor_dashboard, name='vendor_dashboard'),
    path('vendor/add-store/', views.add_store, name='add_store'),
    path('vendor/store/<int:pk>/edit/', views.update_store, name='update_store'),
    path('vendor/store/<int:pk>/delete/', views.delete_store, name='delete_store'),
    path('vendor/add-product/', views.add_product, name='add_product'),
    path('vendor/product/<int:pk>/edit/', views.update_product, name='update_product'),
    path('vendor/product/<int:pk>/delete/', views.delete_product, name='delete_product'),

    path('reset-password/', views.request_password_reset, name='request_reset'),
    path('rp/<str:token>/', views.reset_user_password, name='reset_password'),

    path('api/stores/', views.api_get_stores, name='api_get_stores'),
    path('api/products/', views.api_get_products, name='api_get_products'),
    path('api/stores/add/', views.api_add_store, name='api_add_store'),

    path('reddit/', views.reddit_feed, name='reddit_feed'),
]
