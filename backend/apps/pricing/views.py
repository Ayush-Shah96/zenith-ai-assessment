from django.utils import timezone
from rest_framework.viewsets import ModelViewSet
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Price, PriceHistory
from .serializers import PriceSerializer
from apps.core.permissions import IsSalesStaff, IsAdmin, IsManagerOrAdmin

class PriceViewSet(ModelViewSet):
    queryset = Price.objects.select_related("product", "created_by", "approved_by").prefetch_related("history")
    serializer_class = PriceSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["product__name", "product__sku"]
    ordering_fields = ["price", "valid_until", "created_at"]

    def get_permissions(self):
        if self.action == "create":
            return [IsAdmin()]
        if self.action in {"update", "partial_update"}:
            return [IsManagerOrAdmin()]
        if self.action == "destroy":
            return [IsAdmin()]
        return [IsSalesStaff()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.query_params.get("current") == "true":
            today = timezone.now().date()
            qs = qs.filter(
                approval_status="APPROVED",
                valid_from__lte=today
            ).filter(
                models_Q_or_valid_until_null()
            )
        return qs

def models_Q_or_valid_until_null():
    from django.db.models import Q
    today = timezone.now().date()
    return Q(valid_until__isnull=True) | Q(valid_until__gte=today)
