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