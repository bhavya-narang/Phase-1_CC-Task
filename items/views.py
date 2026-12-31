from rest_framework import generics
from rest_framework.permissions import SAFE_METHODS, AllowAny

from accounts.permissions import IsSeller

from .models import Item
from .permissions import IsItemOwner
from .serializers import ItemSerializer

from django.db.models import Avg
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsBuyer
from orders.models import OrderItem
from .models import Review
from .serializers import ReviewSerializer

from django_filters.rest_framework import DjangoFilterBackend
from .filters import ItemFilter

class ItemListCreate(generics.ListCreateAPIView):
    queryset = (Item.objects.filter(is_active=True)
            .annotate(avg_rating=Avg("reviews__rating"))
            .order_by("-created_at"))
    serializer_class = ItemSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = ItemFilter

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsSeller()]
        return [AllowAny()]

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)


class ItemDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = (Item.objects.filter(is_active=True)
            .annotate(avg_rating=Avg("reviews__rating"))
            .order_by("-created_at"))
    serializer_class = ItemSerializer

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsSeller(), IsItemOwner()]

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()

class ItemReviews(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsBuyer()]
        return [AllowAny()]

    def get(self, request, pk):
        item = get_object_or_404(Item, pk=pk, is_active=True)
        reviews = item.reviews.select_related("user").order_by("-created_at")
        return Response(ReviewSerializer(reviews, many=True).data)

    def post(self, request, pk):
        item = get_object_or_404(Item, pk=pk, is_active=True)
        if not OrderItem.objects.filter(order__buyer=request.user, item=item).exists():
            raise PermissionDenied("You can only review items you've bought.")

        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review, created = Review.objects.update_or_create(
            user=request.user, item=item, defaults=serializer.validated_data)
        return Response(ReviewSerializer(review).data,
                        status=201 if created else 200)