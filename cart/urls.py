from django.urls import path

from .views import AddToCartView, CartItemDetailView, CartView

urlpatterns = [
    path("cart/", CartView.as_view()),
    path("cart/items/", AddToCartView.as_view()),
    path("cart/items/<int:item_id>/", CartItemDetailView.as_view()),
]