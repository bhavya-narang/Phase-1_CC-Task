from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("items.urls")),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("wallet.urls")),
    path("api/", include("cart.urls")),
    path("api/", include("orders.urls")),
]