from rest_framework.viewsets import ModelViewSet
from rest_framework.filters import OrderingFilter, SearchFilter
from .models import SalesActivity
from .serializers import SalesActivitySerializer
from apps.core.permissions import IsSalesStaff, IsManagerOrAdmin

class SalesActivityViewSet(ModelViewSet):
    queryset = SalesActivity.objects.select_related("employee", "customer").all()
    serializer_class = SalesActivitySerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["customer__company_name", "notes", "activity_type"]
    ordering_fields = ["occurred_at", "follow_up_at", "created_at"]

    def get_permissions(self):
        if self.action in {"destroy"}:
            return [IsManagerOrAdmin()]
        return [IsSalesStaff()]
