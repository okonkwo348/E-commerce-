# E-commerce REST API

[![Django CI](https://github.com/okonkwo348/E-commerce-/actions/workflows/ci.yml/badge.svg)](https://github.com/okonkwo348/E-commerce-/actions/workflows/ci.yml)

A backend portfolio project for browsing products, managing accounts and initiating PayPal sandbox payments. Built with Django REST Framework, with authenticated order access, staff-only user listing and automated regression tests.

## Features

- Account registration and JWT authentication through Djoser and Simple JWT.
- Public, read-only product catalog; product administration through Django admin.
- Authenticated payment creation and customer-specific order history.
- Payment ID, approval state, amount and currency checks before updating an order.
- Duplicate paid-order rejection and conditional database updates.
- Environment-based configuration, OpenAPI schema and interactive Swagger UI.
- 15 automated tests covering payment validation and access control.

## Technology stack

Python 3.13 · Django 5.2 · Django REST Framework · Djoser · Simple JWT · SQLite · PayPal REST SDK · drf-spectacular · GitHub Actions

## Architecture

```mermaid
flowchart LR
    C[API client] --> R[Django URL routing]
    R --> A[DRF authentication and permissions]
    A --> U[Users]
    A --> P[Products]
    A --> O[Orders]
    U --> D[(SQLite)]
    P --> D
    O --> D
    O --> PP[PayPal sandbox]
    PP -. Browser redirect .-> R
```

See [architecture notes](docs/architecture.md) and [API reference](docs/api.md).

## Local setup

```bash
git clone https://github.com/okonkwo348/E-commerce-.git
cd E-commerce-
python -m venv .venv
```

Activate the environment: Windows CMD: `.venv\Scripts\activate.bat`; Linux/macOS: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` (`copy .env.example .env` in CMD or `cp .env.example .env` in Bash). Generate a local secret with `python -c "import secrets; print(secrets.token_urlsafe(50))"` and place it in `.env` as `DJANGO_SECRET_KEY`. Set `DJANGO_DEBUG=True` for local development only. Placeholder PayPal credentials are sufficient for mocked tests; real sandbox payments require valid sandbox credentials. Environment variables already set in the shell take precedence over `.env`.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open [Swagger UI](http://127.0.0.1:8000/swagger-docs/) or [Django admin](http://127.0.0.1:8000/admin/). Create a product in admin before trying payment creation.

## Main endpoints

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/auth/users/` | Public registration |
| POST | `/api/auth/jwt/create/` | Public token request |
| POST | `/api/auth/jwt/refresh/` | Refresh token |
| GET | `/api/auth/users/me/` | Authenticated |
| GET | `/api/products/` | Public |
| GET | `/api/users/` | Staff |
| GET | `/api/orders/` | Authenticated, own orders |
| POST | `/api/orders/pay/<product_id>/` | Authenticated |
| GET | `/api/orders/payment/success/` | Public provider redirect, verified server-side |
| GET | `/api/orders/payment/cancel/` | Public |
| GET | `/api/schema/` | Public |
| GET | `/swagger-docs/` | Public |

Use `Authorization: Bearer <access_token>` for authenticated API requests.

## Tests and quality checks

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test -v 2
python manage.py spectacular --file schema.yml --validate --fail-on-warn
```

The 15-test suite includes five payment validation tests, five order access/cancellation tests, four user permission tests and one public product test. Payment verification uses mocked SDK responses, not live financial transactions. The CI workflow runs these checks on pushes and pull requests to main.

## Project structure

```text
store/       Django settings and URL configuration
users/       Custom user model and staff user listing
products/    Product catalog and admin registration
orders/      Order model, payment endpoints and tests
docs/        Architecture and API reference
.github/     Automated checks
```

## Limitations and next steps

This is a sandbox portfolio project, not a production payment service. Live sandbox end-to-end testing and settlement verification remain outstanding. Conditional database updates do not prevent concurrent external payment execution; provider idempotency, webhooks and reconciliation are future work. The legacy PayPal SDK should be replaced with a supported integration before production use. SQLite is the configured database; PostgreSQL, production static serving, HTTPS, secret rotation, monitoring and deployment validation are future work. No active deployment is claimed. The existing product-level `is_paid` field is legacy; payment status belongs to orders. Older orders may have no recorded amount and cannot be verified by the callback.
