from django.test import TestCase
from rest_framework.test import APIClient


class PaymentSuccessTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_missing_payer_id_returns_400(self):
        response = self.client.get(
            "/api/orders/payment/success/",
            {"paymentId": "FAKE123"}
        )

        self.assertEqual(response.status_code, 400)