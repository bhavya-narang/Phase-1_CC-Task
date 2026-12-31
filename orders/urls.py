from django.urls import path

from .views import (CheckoutView, OrderListView, SellerInventoryView,
                    SellerOrdersView, SellerSummaryView)

urlpatterns = [
    path("checkout/", CheckoutView.as_view()),
    path("orders/", OrderListView.as_view()),
    path("seller/inventory/", SellerInventoryView.as_view()),
    path("seller/orders/", SellerOrdersView.as_view()),
    path("seller/summary/", SellerSummaryView.as_view()),
]