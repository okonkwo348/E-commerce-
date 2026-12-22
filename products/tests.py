from django.test import TestCase
from rest_framework.test import APIClient
from .models import Product


class ProductTests(TestCase):
    def test_public_product_list(self):
        Product.objects.create(name='Phone', description='Test', price='1500.00')
        response = APIClient().get('/api/products/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]['name'], 'Phone')
