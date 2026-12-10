"""Tests for the eCommerce app."""

from django.test import TestCase
from django.contrib.auth.models import User, Group
from django.urls import reverse
from .models import Store, Product


class PermissionTests(TestCase):
    """Test that vendor views are protected by group membership."""

    def setUp(self):
        """Create a buyer and log them in."""
        self.buyer = User.objects.create_user('buyer', password='pass')
        buyer_group, _ = Group.objects.get_or_create(name='Buyer')
        self.buyer.groups.add(buyer_group)
        self.client.login(username='buyer', password='pass')

    def test_buyer_cannot_access_vendor_dashboard(self):
        """A buyer should be redirected from the vendor dashboard."""
        response = self.client.get(reverse('vendor_dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_buyer_cannot_add_store(self):
        """A buyer should be redirected from add_store."""
        response = self.client.get(reverse('add_store'))
        self.assertEqual(response.status_code, 302)


class ProductTests(TestCase):
    """Test that a product is linked to its store."""

    def setUp(self):
        """Create a vendor and a store."""
        self.vendor = User.objects.create_user('vendor', password='pass')
        vendor_group, _ = Group.objects.get_or_create(name='Vendor')
        self.vendor.groups.add(vendor_group)
        self.store = Store.objects.create(owner=self.vendor, name='Test Store')

    def test_product_linked_to_store(self):
        """A product must be assigned to a specific store."""
        product = Product.objects.create(store=self.store, name='Test', price=10, stock=5)
        self.assertEqual(product.store, self.store)
