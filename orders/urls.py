from django.urls import path
from .views import CreatePaymentView, PaymentSuccessView, PaymentCancelView, MyOrderListView

urlpatterns = [
    path('', MyOrderListView.as_view(), name='my-orders'),
    path('pay/<int:product_id>/', CreatePaymentView.as_view(), name='create-payment'),
    path('payment/success/', PaymentSuccessView.as_view(), name='payment-success'),
    path('payment/cancel/', PaymentCancelView.as_view(), name='payment-cancel'),
]
