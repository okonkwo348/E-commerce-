from rest_framework import views, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated,AllowAny
from .models import Order
from products.models import Product
from .serializers import OrderSerializer
import paypalrestsdk
from django.conf import settings
from decimal import Decimal, InvalidOperation

class CreatePaymentView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id)
            
            paypalrestsdk.configure({
                "mode": settings.PAYPAL_MODE,
                "client_id": settings.PAYPAL_CLIENT_ID,
                "client_secret": settings.PAYPAL_CLIENT_SECRET
            })
            payment = paypalrestsdk.Payment({
                "intent": "sale",
                "payer": {"payment_method": "paypal"},
                "redirect_urls": {
                    "return_url": "http://localhost:8000/api/orders/payment/success/",
                    "cancel_url": "http://localhost:8000/api/orders/payment/cancel/"
                },
                "transactions": [{
                    "amount": {
                        "total": str(product.price),
                        "currency": "USD"
                    },
                    "description": f"Payment for {product.name}"
                }]
            })

            if payment.create():
                for link in payment.links:
                    if link.rel == "approval_url":
                        approval_url = link.href
                        # Create order
                        order = Order.objects.create(
                            user=request.user,
                            product=product,
                            paypal_payment_id=payment.id,
                            amount=product.price,
                            currency="USD"
                        )
                        return Response({"payment_url": approval_url, "order_id": order.id})
            else:
                return Response({"error": payment.error}, status=status.HTTP_400_BAD_REQUEST)

        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

class PaymentSuccessView(views.APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        payment_id = request.GET.get('paymentId')
        payer_id = request.GET.get('PayerID')
        if not payment_id or not payer_id:
            return Response(
                {"error": "Missing payment information"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            order = Order.objects.get(paypal_payment_id=payment_id)

            if order.amount is None:
                return Response(
                    {"error": "Order amount is unavailable"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if order.is_paid:
                return Response(
                    {"error": "Order is already paid"},
                    status=status.HTTP_409_CONFLICT
                )
            payment = paypalrestsdk.Payment.find(payment_id)
            if payment.execute({"payer_id": payer_id}):
                if payment.id != order.paypal_payment_id:
                    return Response(
                        {"error": "Payment ID mismatch"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                if payment.state != "approved":
                    return Response(
                        {"error": "Payment is not approved"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                transactions = payment.transactions

                if len(transactions) != 1:
                    return Response(
                        {"error": "Unexpected payment transactions"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                payment_amount = transactions[0].amount

                try:
                    paid_amount = Decimal(str(payment_amount.total))
                except (InvalidOperation, TypeError, ValueError):
                    return Response(
                        {"error": "Invalid payment amount"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                if (
                    paid_amount != order.amount
                    or payment_amount.currency != order.currency
                ):
                    return Response(
                        {"error": "Payment amount or currency mismatch"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                order.is_paid = True
                order.save()
                return Response({"message": "Payment successful", "order": OrderSerializer(order).data})
            else:
                return Response({"error": payment.error}, status=status.HTTP_400_BAD_REQUEST)

        except Exception:
            return Response(
                {"error": "Payment verification failed"},
                status=status.HTTP_502_BAD_GATEWAY
        )