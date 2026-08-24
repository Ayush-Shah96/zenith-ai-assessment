from rest_framework.viewsets import ModelViewSet
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Inventory
from .serializers import InventorySerializer
from apps.core.permissions import IsSalesStaff, IsAdmin

class InventoryViewSet(ModelViewSet):
    queryset = Inventory.objects.select_related("product", "warehouse").all()
    serializer_class = InventorySerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["product__name", "product__sku", "warehouse__name", "warehouse__location"]
    ordering_fields = ["quantity", "updated_at"]

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsAdmin()]
        return [IsSalesStaff()]
