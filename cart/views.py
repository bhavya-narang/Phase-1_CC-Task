from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsBuyer

from items.models import Item

from .models import Cart, CartItem
from .serializers import (
    AddToCartSerializer,
    CartSerializer,
    UpdateQuantitySerializer,
)


def get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


class CartView(APIView):
    permission_classes = [IsBuyer]

    def get(self, request):
        cart = get_cart(request.user)
        return Response(CartSerializer(cart).data)

    def delete(self, request):
        cart = get_cart(request.user)
        cart.items.all().delete()
        return Response(CartSerializer(cart).data)


class AddToCartView(APIView):
    permission_classes = [IsBuyer]

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item_id = serializer.validated_data["item_id"]
        quantity = serializer.validated_data["quantity"]

        cart = get_cart(request.user)

        with transaction.atomic():
            item = get_object_or_404(Item.objects.select_for_update().filter(is_active=True), pk=item_id)
            cart_item = CartItem.objects.filter(cart=cart, item=item).first()
            new_quantity = (cart_item.quantity if cart_item else 0) + quantity

            if new_quantity > item.stock:
                return Response(
                    {"error": f"Only {item.stock} {item.unit} of {item.name} available"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if cart_item:
                cart_item.quantity = new_quantity
                cart_item.save()
            else:
                CartItem.objects.create(cart=cart, item=item, quantity=new_quantity)

        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)


class CartItemDetailView(APIView):
    permission_classes = [IsBuyer]

    def patch(self, request, item_id):
        serializer = UpdateQuantitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        quantity = serializer.validated_data["quantity"]

        cart = get_cart(request.user)
        cart_item = get_object_or_404(
            CartItem.objects.select_related("item"), cart=cart, item_id=item_id
        )

        if quantity > cart_item.item.stock:
            return Response(
                {"error": f"Only {cart_item.item.stock} {cart_item.item.unit} available"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart_item.quantity = quantity
        cart_item.save()
        return Response(CartSerializer(cart).data)

    def delete(self, request, item_id):
        cart = get_cart(request.user)
        cart_item = get_object_or_404(CartItem, cart=cart, item_id=item_id)
        cart_item.delete()
        return Response(CartSerializer(cart).data)