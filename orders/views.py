from django.db import transaction
from django.db.models import F
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsBuyer
from cart.models import Cart
from items.models import Item
from wallet.models import Wallet
from .models import Order, OrderItem
from .serializers import OrderSerializer

from django.db.models import DecimalField, Sum

from accounts.permissions import IsSeller

class CheckoutView(APIView):
    permission_classes = [IsBuyer]

    @transaction.atomic
    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        lines = list(cart.items.select_related("item"))
        if not lines:
            raise ValidationError("Your cart is empty.")

        total = sum(line.item.price * line.quantity for line in lines)

        # take stock only if enough is left
        for line in lines:
            updated = Item.objects.filter(
                pk=line.item_id, is_active=True, stock__gte=line.quantity
            ).update(stock=F("stock") - line.quantity)
            if not updated:
                raise ValidationError(f"{line.item.name} is unavailable in that quantity.")

        # take money only if the balance covers it
        paid = Wallet.objects.filter(
            user=request.user, balance__gte=total
        ).update(balance=F("balance") - total)
        if not paid:
            raise ValidationError("Insufficient wallet balance.")

        order = Order.objects.create(buyer=request.user, total=total)
        OrderItem.objects.bulk_create([
            OrderItem(order=order, item=line.item, seller_id=line.item.seller_id,
                      quantity=line.quantity, price=line.item.price)
            for line in lines
        ])

        # stops a double click from ordering the same cart twice
        deleted, _ = cart.items.filter(pk__in=[line.pk for line in lines]).delete()
        if deleted != len(lines):
            raise ValidationError("Cart changed during checkout. Try again.")

        return Response(OrderSerializer(order).data, status=201)

class OrderListView(generics.ListAPIView):
    permission_classes = [IsBuyer]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(buyer=self.request.user).order_by("-created_at")


class SellerInventoryView(APIView):
    permission_classes = [IsSeller]

    def get(self, request):
        items = Item.objects.filter(seller=request.user, is_active=True).order_by("name")
        return Response([
            {"id": i.id, "name": i.name, "price": i.price, "stock": i.stock,
             "low_stock": i.stock <= 5}
            for i in items
        ])


class SellerOrdersView(APIView):
    permission_classes = [IsSeller]

    def get(self, request):
        lines = (OrderItem.objects.filter(seller=request.user)
                 .select_related("item", "order")
                 .order_by("-order__created_at"))
        return Response([
            {"order_id": l.order_id, "item": l.item.name, "quantity": l.quantity,
             "price": l.price, "ordered_at": l.order.created_at}
            for l in lines
        ])


class SellerSummaryView(APIView):
    permission_classes = [IsSeller]

    def get(self, request):
        totals = OrderItem.objects.filter(seller=request.user).aggregate(
            units_sold=Sum("quantity"),
            revenue=Sum(F("quantity") * F("price"),
                        output_field=DecimalField(max_digits=12, decimal_places=2)),
        )
        return Response({"units_sold": totals["units_sold"] or 0,
                         "revenue": totals["revenue"] or 0})