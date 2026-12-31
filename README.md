# Quick-Commerce Store Backend

A simplified Blinkit-style grocery store backend built with Django and Django REST Framework.

## Features
- Signup, login, logout (session authentication)
- Wallet: view balance, simulated top-up, balance can never go negative
- Items: create, list, view, edit, delete
- Cart: add, update quantity, remove, clear, total price, respects stock

## How to run
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py createsuperuser
python3 manage.py runserver
```

## API endpoints
| Method | URL | What it does |
|---|---|---|
| POST | /api/auth/signup/ | Create an account |
| POST | /api/auth/login/ | Log in |
| POST | /api/auth/logout/ | Log out |
| GET | /api/wallet/ | View balance |
| POST | /api/wallet/topup/ | Add money, body `{"amount": "100"}` |
| GET, POST | /api/items/ | List or add items |
| GET, PUT, PATCH, DELETE | /api/items/{id}/ | View, edit or delete one item |
| GET, DELETE | /api/cart/ | View cart with total, or clear it |
| POST | /api/cart/items/ | Add item, body `{"item_id": 1, "quantity": 2}` |
| PATCH, DELETE | /api/cart/items/{id}/ | Change quantity, or remove an item |

## Design decisions
- Passwords are hashed by Django.
- Wallet balance is protected twice: a validator and a database constraint.
- Wallet and cart changes run inside database transactions with row locks.
- Cart is saved in the database, so it persists per user.

## Phase 2

### Features
- Buyer and seller roles, chosen at signup
- Checkout using the wallet
- Ratings and reviews for items you've ordered
- Search, filters and sorting
- Seller dashboard: inventory, orders and sales summary

### New endpoints
| Method | URL | Access |
|---|---|---|
| GET, POST | /api/items/<id>/reviews/ | Anyone can read, buyers who ordered can post |
| POST | /api/checkout/ | Buyer |
| GET | /api/orders/ | Buyer |
| GET | /api/seller/inventory/ | Seller |
| GET | /api/seller/orders/ | Seller |
| GET | /api/seller/summary/ | Seller |

Only sellers can create items, and only the owner can edit or delete them. Cart and wallet are buyer-only.

### Search, filter, sort
`/api/items/?search=milk&category=dairy&min_price=10&max_price=100&in_stock=true&sort=price_asc`

`sort` accepts `price_asc`, `price_desc`, `rating` and `newest`.

### Design decisions
- Checkout runs in one transaction, so a failure changes nothing.
- Deleting an item hides it, which keeps order history intact.
- Rating an item again edits the old review.
- Accounts created before Phase 2 have no role and need to sign up again.

### Tests
Run `python3 manage.py test`.