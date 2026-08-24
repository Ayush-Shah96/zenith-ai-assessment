from rest_framework import serializers
from .models import Price, PriceHistory

class PriceHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceHistory
        fields = "__all__"

class PriceSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_sku = serializers.CharField(source="product.sku", read_only=True)
    history = PriceHistorySerializer(many=True, read_only=True)
    class Meta:
        model = Price
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "history", "product_name", "product_sku", "created_by", "approved_by"]
