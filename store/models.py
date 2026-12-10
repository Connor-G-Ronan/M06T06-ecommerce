"""Models for the eCommerce application."""

from django.db import models
from django.contrib.auth.models import User


class Store(models.Model):
    """A store created by a vendor."""
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stores')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        """Return the store name."""
        return self.name


class Product(models.Model):
    """A product listed in a vendor's store."""
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)

    def __str__(self):
        """Return the product name."""
        return self.name


class Order(models.Model):
    """An invoice for a completed checkout."""
    buyer = models.ForeignKey(User, on_delete=models.CASCADE)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return a short order description."""
        return f'Order #{self.id} by {self.buyer.username}'


class OrderItem(models.Model):
    """A single line item in an order (a product and its quantity)."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        """Return the item description."""
        return f'{self.quantity} x {self.product_name}'


class Review(models.Model):
    """A review left by a buyer on a product."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    buyer = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return a short review description."""
        return f'{self.rating}/5 by {self.buyer.username}'


class ResetToken(models.Model):
    """A one-time token for password resets."""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=500)
    expiry_date = models.DateTimeField()
    used = models.BooleanField(default=False)

    def __str__(self):
        """Return the token owner."""
        return f'Reset token for {self.user.username}'
