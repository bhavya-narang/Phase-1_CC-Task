from django.contrib.auth.models import User
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate

from accounts.models import Profile
from orders.models import Order, OrderItem

from .models import Item, Review
from .views import ItemReviews
from .views import ItemListCreate


class ReviewTests(APITestCase):
    def setUp(self):
        self.seller = User.objects.create_user(username="seller", password="testpass123")
        Profile.objects.create(user=self.seller, role="seller")

        self.buyer = User.objects.create_user(username="buyer", password="testpass123")
        Profile.objects.create(user=self.buyer, role="buyer")

        self.item = Item.objects.create(
            name="Milk", price=30, category="Dairy", stock=10, seller=self.seller
        )

    def buy_item(self):
        order = Order.objects.create(buyer=self.buyer, total=30)
        OrderItem.objects.create(
            order=order, item=self.item, seller=self.seller, quantity=1, price=30
        )

    def post_review(self, rating):
        request = APIRequestFactory().post(
            "/", {"rating": rating, "text": "good"}, format="json"
        )
        force_authenticate(request, user=self.buyer)
        return ItemReviews.as_view()(request, pk=self.item.pk)

    def test_cannot_review_without_buying(self):
        self.assertEqual(self.post_review(4).status_code, 403)

    def test_can_review_after_buying_and_edit_it(self):
        self.buy_item()
        self.assertEqual(self.post_review(4).status_code, 201)
        self.assertEqual(self.post_review(2).status_code, 200)
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(Review.objects.get().rating, 2)

    def test_rating_above_five_is_rejected(self):
        self.buy_item()
        self.assertEqual(self.post_review(6).status_code, 400)


class FilterTests(APITestCase):
    def setUp(self):
        for name, price, stock in [("Milk", 30, 5), ("Milk Bread", 50, 0), ("Rice", 90, 3)]:
            Item.objects.create(name=name, price=price, stock=stock, category="Food")

    def names(self, query):
        request = APIRequestFactory().get("/", query)
        data = ItemListCreate.as_view()(request).data
        if isinstance(data, dict):
            data = data["results"]
        return [item["name"] for item in data]

    def test_search_with_sort(self):
        self.assertEqual(
            self.names({"search": "milk", "sort": "price_desc"}), ["Milk Bread", "Milk"])

    def test_stock_and_price(self):
        self.assertEqual(self.names({"in_stock": "true", "max_price": 40}), ["Milk"])