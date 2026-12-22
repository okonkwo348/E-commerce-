import logging
from decimal import Decimal, InvalidOperation

import paypalrestsdk
from django.conf import settings
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes
from rest_framework import views, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Order
from products.models import Product
from .serializers import OrderSerializer

logger = logging.getLogger(__name__)


def configure_paypal():
    paypalrestsdk.configure({
        "mode": settings.PAYPAL_MODE,
        "client_id": settings.PAYPAL_CLIENT_ID,
        "client_secret": settings.PAYPAL_CLIENT_SECRET,
    })


class CreatePaymentView(views.APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=None, responses={200: OpenApiTypes.OBJECT, 400: OpenApiTypes.OBJECT, 404: OpenApiTypes.OBJECT, 502: OpenApiTypes.OBJECT})
    def post(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=404)
        if product.price <= 0:
            return Response({"error": "Invalid product price"}, status=400)
        try:
            configure_paypal()
            payment = paypalrestsdk.Payment({
                "intent": "sale",
                "payer": {"payment_method": "paypal"},
                "redirect_urls": {
                    "return_url": settings.PAYPAL_RETURN_URL,
                    "cancel_url": settings.PAYPAL_CANCEL_URL,
                },
                "transactions": [{
                    "amount": {"total": str(product.price), "currency": "USD"},
                    "description": f"Payment for {product.name}",
                }],
            })
            if not payment.create():
                return Response({"error": "Payment creation failed"}, status=502)
            approval_url = next((link.href for link in payment.links if link.rel == "approval_url"), None)
            if not approval_url:
                return Response({"error": "Payment approval URL unavailable"}, status=502)
            order = Order.objects.create(
                user=request.user, product=product, paypal_payment_id=payment.id,
                amount=product.price, currency="USD",
            )
            return Response({"payment_url": approval_url, "order_id": order.id})
        except Exception:
            logger.exception("Payment creation failed")
            return Response({"error": "Payment creation failed"}, status=502)


class PaymentSuccessView(views.APIView):
    permission_classes = [AllowAny]

    @extend_schema(parameters=[OpenApiParameter('paymentId', str, required=True), OpenApiParameter('PayerID', str, required=True)], responses={200: OpenApiTypes.OBJECT, 400: OpenApiTypes.OBJECT, 404: OpenApiTypes.OBJECT, 409: OpenApiTypes.OBJECT, 502: OpenApiTypes.OBJECT})
    def get(self, request):
        payment_id = request.query_params.get('paymentId')
        payer_id = request.query_params.get('PayerID')
        if not payment_id or not payer_id:
            return Response({"error": "Missing payment information"}, status=400)
        try:
            order = Order.objects.get(paypal_payment_id=payment_id)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=404)
        except Order.MultipleObjectsReturned:
            logger.error("Multiple orders for payment ID")
            return Response({"error": "Payment verification failed"}, status=502)
        if order.amount is None:
            return Response({"error": "Order amount is unavailable"}, status=400)
        if order.is_paid:
            return Response({"error": "Order is already paid"}, status=409)
        try:
            configure_paypal()
            payment = paypalrestsdk.Payment.find(payment_id)
            if payment.id != order.paypal_payment_id:
                return Response({"error": "Payment ID mismatch"}, status=400)
            if not payment.execute({"payer_id": payer_id}):
                return Response({"error": "Payment execution failed"}, status=400)
            if payment.state != "approved":
                return Response({"error": "Payment is not approved"}, status=400)
            transactions = payment.transactions
            if len(transactions) != 1:
                return Response({"error": "Unexpected payment transactions"}, status=400)
            payment_amount = transactions[0].amount
            try:
                paid_amount = Decimal(str(payment_amount.total))
            except (InvalidOperation, TypeError, ValueError):
                return Response({"error": "Invalid payment amount"}, status=400)
            if not paid_amount.is_finite():
                return Response({"error": "Invalid payment amount"}, status=400)
            if paid_amount != order.amount or payment_amount.currency != order.currency:
                return Response({"error": "Payment amount or currency mismatch"}, status=400)
            updated = Order.objects.filter(pk=order.pk, is_paid=False).update(is_paid=True)
            if not updated:
                return Response({"error": "Order is already paid"}, status=409)
            return Response({"message": "Payment successful"})
        except Exception:
            logger.exception("Payment verification failed")
            return Response({"error": "Payment verification failed"}, status=502)


class PaymentCancelView(views.APIView):
    permission_classes = [AllowAny]

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        return Response({"message": "Payment cancelled"})


class MyOrderListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Order.objects.none()
        return Order.objects.filter(user=self.request.user).order_by('-created_at')
