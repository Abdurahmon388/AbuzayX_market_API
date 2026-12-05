# AbuzayX Market — E-commerce Backend API

A production-ready Django REST Framework backend for an online store:
JWT auth, products & categories, shopping cart, orders with a status
workflow, role-based permissions, Swagger docs, a full Django admin
panel, PostgreSQL, tests, and Docker deployment.

## Stack

- **Django 5 + Django REST Framework**
- **PostgreSQL** (SQLite fallback for quick local testing)
- **SimpleJWT** — access/refresh token authentication
- **drf-spectacular** — OpenAPI schema + Swagger UI + Redoc
- **django-filter** — search, filtering, pagination
- **pytest + pytest-django** — test suite
- **Docker / docker-compose** — one-command deployment
- **Gunicorn** — production WSGI server

## Project layout

```
abuzayx_market/
├── config/                 # Django project settings, URLs, WSGI/ASGI
├── apps/
│   ├── users/               # Custom User model, auth, register/login
│   ├── products/            # Category, Product, ProductImage
│   ├── cart/                 # Cart, CartItem
│   ├── orders/               # Order, OrderItem, status workflow
│   └── common/                # Shared permissions & exception handler
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── pytest.ini / conftest.py
└── .env.example
```

## Quick start — one command (Windows, macOS, Linux)

This is the fastest way to try the project — no PostgreSQL, no manual
steps. It creates a virtual environment, installs everything, sets up
a local SQLite database, runs migrations, optionally creates an admin
account, and starts the server.

**Windows** — double-click `setup.bat`, or run it from `cmd`:
```cmd
setup.bat
```

**macOS / Linux:**
```bash
./setup.sh
```

(If Windows says Python isn't found, install it from
[python.org/downloads](https://www.python.org/downloads/) and check
**"Add python.exe to PATH"** during install, then run `setup.bat` again.)

Now open:
- **API root:** http://127.0.0.1:8000/api/
- **Swagger UI:** http://127.0.0.1:8000/api/docs/
- **Redoc:** http://127.0.0.1:8000/api/redoc/
- **Admin panel:** http://127.0.0.1:8000/admin/

Run the script again any time (e.g. after pulling new changes) — it's
safe to re-run and skips steps that are already done.

### Doing it manually instead

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # Windows: copy .env.example .env
# .env already defaults to USE_SQLITE=True, so no DB setup is needed

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Quick start — PostgreSQL locally

1. Create a database and user matching `.env` (or edit `.env` to match
   your own PostgreSQL credentials), and set `USE_SQLITE=False`:
   ```sql
   CREATE DATABASE abuzayx_market;
   CREATE USER abuzayx WITH PASSWORD 'abuzayx_password';
   GRANT ALL PRIVILEGES ON DATABASE abuzayx_market TO abuzayx;
   ```
2. `cp .env.example .env` and make sure `USE_SQLITE=False` (or remove
   the line — it defaults to `False`).
3. `pip install -r requirements.txt`
4. `python manage.py migrate`
5. `python manage.py createsuperuser`
6. `python manage.py runserver`

## Run with Docker (recommended for a demo / deployment)

```bash
cp .env.example .env
docker compose up --build
```

This starts PostgreSQL + the Django app (via Gunicorn) together.
Migrations and `collectstatic` run automatically on container start.
Then create an admin account:

```bash
docker compose exec web python manage.py createsuperuser
```

The API is now available at `http://localhost:8000/`.

## Running the tests

```bash
pip install -r requirements.txt
pytest
```

The test suite (32 tests) runs against SQLite automatically — no
database setup needed — and covers auth, product permissions, cart
math, checkout, stock handling, and the order status workflow.

## Roles

- **user** (default on registration) — can browse products, manage
  their own cart, place orders, and see only their own order history.
- **admin** (`is_staff=True` or `role="admin"`) — can additionally
  manage categories/products/images, view every user's orders, and
  move orders through their status workflow. Admins also get access
  to the Django `/admin/` panel.

Promote a user to admin either via `/admin/` or the shell:

```bash
python manage.py shell -c "
from apps.users.models import User
u = User.objects.get(username='someuser')
u.role = 'admin'
u.is_staff = True
u.save()
"
```

## API overview

All endpoints are prefixed with `/api/`. Full interactive docs (with
request/response schemas) live at `/api/docs/`.

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Create a new (regular) account |
| POST | `/api/auth/login/` | Get `access` + `refresh` JWT tokens |
| POST | `/api/auth/token/refresh/` | Exchange a refresh token for a new access token |
| GET/PATCH | `/api/auth/me/` | View/update your own profile |
| GET/PATCH | `/api/auth/admin/users/` | Admin: list/update users (e.g. change role) |

### Products & Categories
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/categories/` | List categories |
| POST/PATCH/DELETE | `/api/categories/` | Admin only |
| GET | `/api/products/?search=&category=&min_price=&max_price=&in_stock=` | Search/filter/paginate products |
| GET | `/api/products/<slug>/` | Product detail |
| POST/PATCH/DELETE | `/api/products/<slug>/` | Admin only |
| POST | `/api/products/<slug>/images/` | Admin: upload a product image |

### Cart (requires login)
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/cart/` | View your cart (auto-created) |
| POST | `/api/cart/items/` | `{"product_id": 1, "quantity": 2}` |
| PATCH | `/api/cart/items/<id>/` | Change quantity |
| DELETE | `/api/cart/items/<id>/` | Remove an item |

### Orders
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/orders/` | Your own order history |
| POST | `/api/orders/` | Checkout: `{"shipping_address": "..."}` turns your cart into an order |
| GET | `/api/orders/<id>/` | Order detail (owner or admin) |
| GET | `/api/admin/orders/` | Admin: every order |
| PATCH | `/api/admin/orders/<id>/status/` | Admin: `{"status": "confirmed"}` |

**Order status workflow:** `pending → confirmed → shipped → delivered`,
or `pending`/`confirmed → cancelled` (which restocks the items).
Invalid transitions (e.g. `pending → shipped`) are rejected with `400`.

## Notes on design decisions

- **Stock safety:** checkout uses `select_for_update()` + a DB
  transaction so two simultaneous checkouts can't oversell the same
  product.
- **Price snapshot:** `OrderItem` stores `product_name` and
  `unit_price` at the time of purchase, so later price/name changes
  never alter historical orders.
- **Server-side totals:** cart and order totals are always computed
  from the database, never trusted from the client.
"# AbuzayX_market_API" 
