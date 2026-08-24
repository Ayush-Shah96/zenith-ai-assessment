from rest_framework import serializers
from .models import Customer, CustomerContact

class CustomerContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerContact
        fields = "__all__"

class CustomerSerializer(serializers.ModelSerializer):
    assigned_employee_name = serializers.CharField(source="assigned_employee.full_name", read_only=True)
    contacts = CustomerContactSerializer(many=True, read_only=True)
    class Meta:
        model = Customer
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "contacts", "assigned_employee_name"]
