from rest_framework import serializers
from .models import Quote, QuoteItem

class QuoteItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    class Meta:
        model = QuoteItem
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "product_name"]

class QuoteSerializer(serializers.ModelSerializer):
    items = QuoteItemSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source="customer.company_name", read_only=True)
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Quote
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "created_by", "items", "customer_name", "total_amount"]

    def get_total_amount(self, obj):
        return float(obj.total_amount)
