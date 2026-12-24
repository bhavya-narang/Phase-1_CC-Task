from decimal import Decimal

from rest_framework import serializers

from items.serializers import ItemSerializer

from .models import Cart, CartItem


class CartItemSerializer(serializers.ModelSerializer):
    item = ItemSerializer(read_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = ["id", "item", "quantity", "subtotal"]


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ["items", "total"]

    def get_total(self, cart):
        total = sum((ci.subtotal for ci in cart.items.all()), Decimal("0.00"))
        return f"{total:.2f}"


class AddToCartSerializer(serializers.Serializer):
    item_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, default=1)


class UpdateQuantitySerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)