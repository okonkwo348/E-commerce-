from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from rest_framework.test import APIClient
from .models import CustomUser


class UserPermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.customer = CustomUser.objects.create_user(username='customer')
        self.staff = CustomUser.objects.create_user(username='staff', is_staff=True)

    def test_anonymous_cannot_list_users(self):
        self.assertIn(self.client.get('/api/users/').status_code, (401, 403))

    def test_customer_cannot_list_users(self):
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.client.get('/api/users/').status_code, 403)

    def test_staff_can_list_users(self):
        self.client.force_authenticate(self.staff)
        response = self.client.get('/api/users/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)
        self.assertNotIn('password', response.data[0])

    def test_djoser_customer_cannot_see_other_users(self):
        self.client.force_authenticate(self.customer)
        response = self.client.get('/api/auth/users/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['id'] for item in response.data], [self.customer.pk])
