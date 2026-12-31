from django.db.models import F
from django_filters import rest_framework as filters

from .models import Item


class ItemFilter(filters.FilterSet):
    search = filters.CharFilter(field_name="name", lookup_expr="icontains")
    category = filters.CharFilter(field_name="category", lookup_expr="iexact")
    min_price = filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = filters.NumberFilter(field_name="price", lookup_expr="lte")
    in_stock = filters.BooleanFilter(method="filter_in_stock")
    sort = filters.ChoiceFilter(
        method="apply_sort",
        choices=[(c, c) for c in ["price_asc", "price_desc", "rating", "newest"]],
    )

    class Meta:
        model = Item
        fields = []

    def filter_in_stock(self, queryset, name, value):
        return queryset.filter(stock__gt=0) if value else queryset

    def apply_sort(self, queryset, name, value):
        order = {
            "price_asc": F("price").asc(),
            "price_desc": F("price").desc(),
            "rating": F("avg_rating").desc(nulls_last=True),
            "newest": F("created_at").desc(),
        }[value]
        return queryset.order_by(order, "-id")