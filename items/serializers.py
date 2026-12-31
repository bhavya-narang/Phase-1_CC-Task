from rest_framework import serializers

from .models import Item, Review


class ItemSerializer(serializers.ModelSerializer):
    avg_rating = serializers.FloatField(read_only=True)

    class Meta:
        model = Item
        fields = "__all__"
        read_only_fields = ["seller", "is_active"]


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Review
        fields = ["id", "user", "rating", "text", "created_at"]