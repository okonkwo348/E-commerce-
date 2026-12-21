from django.test import TestCase
from rest_framework.test import APIClient
from users.models import CustomUser
from products.models import Product
from orders.models import Order
from decimal import Decimal
from unittest.mock import patch, MagicMock


class PaymentSuccessTests(TestCase):

    def test_duplicate_payment_returns_409(self):
        self.order.is_paid = True
        self.order.save()

        with patch(
            "orders.views.paypalrestsdk.Payment.find"
        ) as mock_find:

            response = self.client.get(
                "/api/orders/payment/success/",
                {
                    "paymentId": "FAKE123",
                    "PayerID": "PAYER123"
                }
            )

            mock_find.assert_not_called()

        self.assertEqual(response.status_code, 409)

        self.assertEqual(
            response.data["error"],
            "Order is already paid"
        )

        self.order.refresh_from_db()
        self.assertTrue(self.order.is_paid)

    
    def test_successful_payment_marks_order_as_paid(self):
            mock_payment = MagicMock()
        
            mock_payment.id = "FAKE123"
            mock_payment.state = "approved"
            mock_payment.execute.return_value = True
        
            mock_amount = MagicMock()
            mock_amount.total = "1500.00"
            mock_amount.currency = "USD"
        
            mock_transaction = MagicMock()
            mock_transaction.amount = mock_amount
        
            mock_payment.transactions = [mock_transaction]
        
            with patch(
                "orders.views.paypalrestsdk.Payment.find",
                return_value=mock_payment
            ):
                response = self.client.get(
                    "/api/orders/payment/success/",
                    {
                        "paymentId": "FAKE123",
                        "PayerID": "PAYER123"
                    }
                )
        
                self.assertEqual(response.status_code, 200)
        
                self.assertEqual(
                        response.data["message"],
                        "Payment successful"
                    )
        
                self.order.refresh_from_db()
        
                self.assertTrue(self.order.is_paid)

    
    def test_amount_mismatch_returns_400(self):
        mock_payment = MagicMock()
    
        mock_payment.id = "FAKE123"
        mock_payment.state = "approved"
        mock_payment.execute.return_value = True
    
        mock_amount = MagicMock()
        mock_amount.total = "500.00"
        mock_amount.currency = "USD"
    
        mock_transaction = MagicMock()
        mock_transaction.amount = mock_amount
    
        mock_payment.transactions = [mock_transaction]
    
        with patch(
            "orders.views.paypalrestsdk.Payment.find",
            return_value=mock_payment
        ):
            response = self.client.get(
                "/api/orders/payment/success/",
                {
                    "paymentId": "FAKE123",
                    "PayerID": "PAYER123"
                }
            )
    
            self.assertEqual(response.status_code, 400)
    
            self.assertEqual(
                    response.data["error"],
                    "Payment amount or currency mismatch"
                )
    
            self.order.refresh_from_db()
    
            self.assertFalse(self.order.is_paid)

    def test_currency_mismatch_returns_400(self):
        mock_payment = MagicMock()

        mock_payment.id = "FAKE123"
        mock_payment.state = "approved"
        mock_payment.execute.return_value = True

        mock_amount = MagicMock()
        mock_amount.total = "1500.00"
        mock_amount.currency = "EUR"

        mock_transaction = MagicMock()
        mock_transaction.amount = mock_amount

        mock_payment.transactions = [mock_transaction]

        with patch(
            "orders.views.paypalrestsdk.Payment.find",
            return_value=mock_payment
        ):
            response = self.client.get(
                "/api/orders/payment/success/",
                {
                    "paymentId": "FAKE123",
                    "PayerID": "PAYER123"
                }
            )

            self.assertEqual(response.status_code, 400)

            self.assertEqual(
                    response.data["error"],
                    "Payment amount or currency mismatch"
                )

            self.order.refresh_from_db()

            self.assertFalse(self.order.is_paid)


        
    def setUp(self):
        self.client = APIClient()

        self.user = CustomUser.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

        self.product = Product.objects.create(
            name="Samsung",
            description="Test product",
            price=Decimal("1500.00")
        )

        self.order = Order.objects.create(
            user=self.user,
            product=self.product,
            paypal_payment_id="FAKE123",
            amount=self.product.price,
            currency="USD"
        )

    def test_missing_payer_id_returns_400(self):
        response = self.client.get(
            "/api/orders/payment/success/",
            {"paymentId": "FAKE123"}
        )

        self.assertEqual(response.status_code, 400)