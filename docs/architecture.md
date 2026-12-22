# Architecture

The application is a Django monolith divided into users, products and orders. URL configuration dispatches requests to DRF views, which enforce permissions and use serializers for API representations. Django ORM persists records in SQLite.

## Data relationships

```mermaid
erDiagram
    CUSTOM_USER ||--o{ ORDER : owns
    PRODUCT ||--o{ ORDER : references
    ORDER {
        int id
        string paypal_payment_id
        decimal amount
        string currency
        boolean is_paid
        datetime created_at
    }
```

## Payment lifecycle

```mermaid
sequenceDiagram
    participant C as Customer browser
    participant A as Django API
    participant D as Database
    participant P as PayPal sandbox
    C->>A: POST pay/product_id with JWT
    A->>D: Read product and price
    A->>P: Create payment
    P-->>A: Payment ID and approval URL
    A->>D: Save unpaid order with amount and currency
    A-->>C: Approval URL and order ID
    C->>P: Approve payment
    P-->>C: Redirect URL
    C->>A: GET success with paymentId and PayerID
    A->>D: Find unpaid order
    A->>P: Find and execute payment
    P-->>A: Payment response
    A->>A: Validate ID, approval state, amount and currency
    A->>D: Conditionally mark order paid
    A-->>C: Success response
```

Cancellation returns a message without changing the order's paid flag. The callback is public because it is reached by browser redirect; it does not return private order details. It relies on provider verification rather than trusting query parameters as proof of payment.

## Security boundaries

JWT or session authentication identifies users. The default API permission requires authentication, with explicit public exceptions. Staff listing uses IsAdminUser (is_staff). Order history filters by request.user. Djoser hides other users from regular customers. These controls are covered by automated tests.

The external payment execution and database update are not a single atomic operation. A failed database update after provider execution requires reconciliation, and concurrent callbacks can still attempt execution. Approved payment state is not independently verified settlement. These are known production limitations.
