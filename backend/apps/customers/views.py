from rest_framework.viewsets import ModelViewSet
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Customer
from .serializers import CustomerSerializer
from apps.core.permissions import IsSalesStaff, IsAdmin

class CustomerViewSet(ModelViewSet):
    queryset = Customer.objects.select_related("assigned_employee").prefetch_related("contacts")
    serializer_class = CustomerSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["company_name", "industry", "city", "state"]
    ordering_fields = ["company_name", "created_at"]

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsAdmin()]
        return [IsSalesStaff()]
