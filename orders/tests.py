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

        self.assertEqual(from django.test import TestCase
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

class OrderPermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = CustomUser.objects.create_user(username='buyer')
        self.other = CustomUser.objects.create_user(username='other')
        self.product = Product.objects.create(name='Phone', description='Test', price=Decimal('1500.00'))
        self.order = Order.objects.create(user=self.user, product=self.product, paypal_payment_id='OWN', amount=self.product.price)
        Order.objects.create(user=self.other, product=self.product, paypal_payment_id='OTHER', amount=self.product.price)

    def test_anonymous_cannot_create_payment(self):
        with patch('orders.views.paypalrestsdk.Payment') as payment:
            response = self.client.post(f'/api/orders/pay/{self.product.pk}/')
            self.assertIn(response.status_code, (401, 403))
            payment.assert_not_called()

    def test_anonymous_cannot_list_orders(self):
        self.assertIn(self.client.get('/api/orders/').status_code, (401, 403))

    def test_customer_only_sees_own_orders(self):
        self.client.force_authenticate(self.user)
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['id'] for item in response.data], [self.order.pk])

    def test_unknown_payment_returns_404(self):
        with patch('orders.views.paypalrestsdk.Payment.find') as find:
            response = self.client.get('/api/orders/payment/success/', {'paymentId': 'UNKNOWN', 'PayerID': 'PAYER'})
            self.assertEqual(response.status_code, 404)
            find.assert_not_called()

    def test_cancel_does_not_mark_order_paid(self):
        response = self.client.get('/api/orders/payment/cancel/')
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertFalse(self.order.is_paid)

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