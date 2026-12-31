from django.urls import path

from .views import ItemDetail, ItemListCreate, ItemReviews

urlpatterns = [
    path("items/", ItemListCreate.as_view()),
    path("items/<int:pk>/", ItemDetail.as_view()),
    path("items/<int:pk>/reviews/", ItemReviews.as_view()),
]