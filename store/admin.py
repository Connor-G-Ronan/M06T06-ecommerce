from django.contrib import admin
from .models import Store, Product, Review, Order, ResetToken


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'store', 'price', 'stock')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'buyer', 'rating', 'is_verified')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('buyer', 'total_price', 'created_at')


@admin.register(ResetToken)
class ResetTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'expiry_date', 'used')
