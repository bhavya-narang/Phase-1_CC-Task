from rest_framework import generics
from rest_framework.permissions import SAFE_METHODS, AllowAny

from accounts.permissions import IsSeller

from .models import Item
from .permissions import IsItemOwner
from .serializers import ItemSerializer


class ItemListCreate(generics.ListCreateAPIView):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsSeller()]
        return [AllowAny()]

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)


class ItemDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsSeller(), IsItemOwner()]