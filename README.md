# Rice E-commerce Backend

A modular Django REST Framework API for a rice store. The backend uses PostgreSQL in deployment, SimpleJWT authentication, Django Filter, Pillow, and drf-spectacular. Local development and automated tests use SQLite unless `DATABASE_URL` is configured.

## Requirements

- Python 3.13 (Python 3.12+ is supported by the selected dependencies)
- PostgreSQL for a persistent production database

## Local setup

From the project directory, create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

By default, the project uses a local SQLite database. To use PostgreSQL, set `DATABASE_URL` directly in the process environment before running Django:

```powershell
$env:DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/DATABASE"
$env:DJANGO_SECRET_KEY = "replace-with-a-private-random-secret"
```

Do not commit real database credentials or secret keys. `DEBUG` is disabled in all environments; local development gets an ephemeral generated key unless `DJANGO_SECRET_KEY` is set. Render requires its generated private `DJANGO_SECRET_KEY`.

Run migrations, create an administrator, and start the development server:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Run the test suite:

```powershell
python manage.py test
```

Create repeatable, clearly marked test data (amounts and package inventory are generated for development only):

```powershell
python manage.py seed_data
python manage.py seed_data --users 20 --products 30 --orders 25 --discounts 6 --seed 42
python manage.py seed_data --clear
```

The command defaults to 10 customers, 18 products (54 weight variants), 12 orders and 4 discount codes. Test customers use `+999...` phone numbers and `example.invalid` emails; their default password is `RiceDemo123!` and is stored using Django's password hasher. Change it with `--password`. Re-running the command replaces only records in its reserved seed namespace. `--clear` deletes only unreferenced seed records and preserves seed products/discounts still referenced by non-seed carts or orders. Do not use sample data or default passwords in production.

## Applications and data model

- `accounts`: phone-number user model, registration, JWT login/refresh/blacklisting, profile, and password change.
- `products`: categories, products, image gallery, and package-weight variants.
- `cart`: one cart per user and unique variant items; prices and totals are calculated from current server-side variant prices.
- `orders`: order and item snapshots; order creation reserves stock transactionally, and eligible cancellation restores it.
- `payments`: one payment per order, idempotent initiation, and a mock gateway verification adapter.
- `discounts`: percentage/fixed codes, validity and order limits, and redemption records.

## API endpoints

All API paths are under `/api/`.

| Area | Endpoints |
| --- | --- |
| Authentication | `POST auth/register/`, `POST auth/login/`, `POST auth/token/refresh/`, `POST auth/logout/`, `GET/PATCH auth/profile/`, `POST auth/change-password/` |
| Catalog | `GET/POST products/`, `GET/PATCH/DELETE products/{slug}/`, `GET/POST categories/`, `GET/POST variants/`, `GET/POST product-images/` |
| Cart | `GET cart/`, `POST cart/items/`, `PATCH/DELETE cart/items/{id}/` |
| Orders | `POST orders/create/`, `GET orders/`, `GET orders/{id}/`, `POST orders/{id}/cancel/`, admin `PATCH orders/{id}/status/` |
| Payments | `POST payments/` to initiate, `GET payments/{id}/`, `POST payments/{id}/verify/` |
| Discounts | `POST discounts/validate/`, admin CRUD at `discounts/codes/` |
| API docs | Swagger UI at `/api/docs/`, OpenAPI schema at `/api/schema/`, ReDoc at `/api/redoc/` |

Product listing supports search via `?search=`, category slug, rice type, weight, minimum/maximum price, and ordering via `?ordering=price` or `?ordering=-created_at`. Responses are paginated.

Administrative catalog and discount changes require a user whose role is `ADMIN`. Django superusers are created with that role.

## Payment behavior

The mock gateway creates a server-side transaction identifier. The verification endpoint accepts no client-provided “success” flag and only updates the order after the backend gateway adapter verifies the stored transaction. Local development enables mock auto-approval for tests; the Render blueprint disables it. This mock is not a real payment integration and must be replaced with a provider adapter (for example, Zarinpal) before accepting real payments.

## Render deployment

The included `render.yaml` defines a Python web service and a PostgreSQL database. Review the service/database plans and hostname before deploying. Render generates `DJANGO_SECRET_KEY` and injects `DATABASE_URL`; `DEBUG` remains `False`, and `DJANGO_ALLOWED_HOSTS` is set to the declared service hostname.

- **Build command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- **Start command:** `python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
- **Database:** the Render PostgreSQL connection string is read directly from `DATABASE_URL` in `config/settings.py`.
- **Migrations:** the start command applies migrations. To apply them manually, run `python manage.py migrate` with `DATABASE_URL` configured.
- **Static files:** WhiteNoise is intentionally not used. `collectstatic` gathers Django static assets, but Gunicorn does not serve them; configure a separate static host/CDN if the Django admin UI needs styled assets.
- HTTPS redirection, secure cookies, and one-year HSTS are enabled by the Render blueprint. HSTS subdomain inclusion and browser preload are intentionally not enabled for the shared Render hostname; enable them only after reviewing a custom domain and all of its subdomains.

The Render free PostgreSQL plan may have limits or expiration; use an appropriate persistent plan for production data.
