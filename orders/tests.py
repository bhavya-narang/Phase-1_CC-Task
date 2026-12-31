from django.contrib.auth.models import User
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate

from accounts.models import Profile
from cart.models import Cart, CartItem
from items.models import Item
from wallet.models import Wallet

from .views import CheckoutView, SellerSummaryView


class OrderTests(APITestCase):
    def setUp(self):
        self.seller = User.objects.create_user(username="seller", password="testpass123")
        Profile.objects.create(user=self.seller, role="seller")
        self.buyer = User.objects.create_user(username="buyer", password="testpass123")
        Profile.objects.create(user=self.buyer, role="buyer")
        self.item = Item.objects.create(
            name="Milk", price=30, category="Dairy", stock=10, seller=self.seller)
        cart, _ = Cart.objects.get_or_create(user=self.buyer)
        CartItem.objects.create(cart=cart, item=self.item, quantity=2)

    def set_balance(self, amount):
        Wallet.objects.update_or_create(user=self.buyer, defaults={"balance": amount})

    def call(self, view, user, method="get"):
        request = getattr(APIRequestFactory(), method)("/")
        force_authenticate(request, user=user)
        return view.as_view()(request)

    def test_checkout_updates_sales(self):
        self.set_balance(100)
        self.assertEqual(self.call(CheckoutView, self.buyer, "post").status_code, 201)
        data = self.call(SellerSummaryView, self.seller).data
        self.assertEqual(data["units_sold"], 2)
        self.assertEqual(data["revenue"], 60)

    def test_low_balance_keeps_stock(self):
        self.set_balance(10)
        self.assertEqual(self.call(CheckoutView, self.buyer, "post").status_code, 400)
        self.item.refresh_from_db()
        self.assertEqual(self.item.stock, 10)

    def test_buyer_cannot_see_dashboard(self):
        self.assertEqual(self.call(SellerSummaryView, self.buyer).status_code, 403)