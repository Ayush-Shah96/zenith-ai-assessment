from rest_framework import serializers
from .models import SalesActivity

class SalesActivitySerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    customer_name = serializers.CharField(source="customer.company_name", read_only=True)
    class Meta:
        model = SalesActivity
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "employee_name", "customer_name"]
