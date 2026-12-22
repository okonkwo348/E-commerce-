# API reference

Base URL: `http://127.0.0.1:8000`. Examples use Bash curl syntax; Swagger UI is an alternative on Windows. Use a disposable local account and sandbox credentials only.

## Register and authenticate

```bash
curl -X POST http://127.0.0.1:8000/api/auth/users/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"demo_customer","password":"Example-local-password-123!"}'
curl -X POST http://127.0.0.1:8000/api/auth/jwt/create/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"demo_customer","password":"Example-local-password-123!"}'
```

The token response contains access and refresh tokens. Refresh using POST `/api/auth/jwt/refresh/` with a JSON `refresh` field. Use the access token as a Bearer token.

## Browse products and list orders

```bash
curl http://127.0.0.1:8000/api/products/
curl http://127.0.0.1:8000/api/orders/ -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

Product results contain id, name, description, price and legacy is_paid. Order results contain id, product, amount, currency, is_paid and created_at. Orders are scoped to the authenticated customer.

## Initiate payment

```bash
curl -X POST http://127.0.0.1:8000/api/orders/pay/1/ \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

Replace 1 with an existing product ID. A successful request returns `payment_url` and `order_id`. Open the URL in a browser and approve using a PayPal sandbox buyer account. Valid sandbox API credentials are required.

## Callback behavior

GET `/api/orders/payment/success/?paymentId=...&PayerID=...` is a provider redirect, not a read-only status endpoint. Do not manually replay it for real payments. Success returns `{"message":"Payment successful"}`. Missing information or mismatched payment data returns 400, unknown order 404, already paid order 409, and verification infrastructure failures 502. GET `/api/orders/payment/cancel/` returns a cancellation message without marking the order paid.

## Staff and documentation

GET `/api/users/` requires staff privileges and returns id, username and email. Non-staff authenticated users receive 403. Anonymous protected requests may receive 401 or 403 depending on authentication configuration. Swagger UI is at `/swagger-docs/` and the OpenAPI schema at `/api/schema/`.
