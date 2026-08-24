from rest_framework import serializers
from .models import Inventory

class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    stock_status = serializers.CharField(read_only=True)
    class Meta:
        model = Inventory
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "product_name", "warehouse_name", "stock_status"]
