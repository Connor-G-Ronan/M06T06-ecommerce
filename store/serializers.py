"""Serializers for the eCommerce API."""

from rest_framework import serializers
from .models import Store, Product


class StoreSerializer(serializers.ModelSerializer):
    """Serializer for the Store model."""
    class Meta:
        model = Store
        fields = ['id', 'owner', 'name', 'description']


class ProductSerializer(serializers.ModelSerializer):
    """Serializer for the Product model."""
    class Meta:
        model = Product
        fields = ['id', 'store', 'name', 'description', 'price', 'stock']
