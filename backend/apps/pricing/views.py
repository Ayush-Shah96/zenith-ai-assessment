from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.viewsets import ModelViewSet

from apps.core.permissions import IsAdmin, IsManagerOrAdmin, IsSalesStaff

from .models import Price, PriceHistory
from .serializers import PriceSerializer


class PriceViewSet(ModelViewSet):
    queryset = (
        Price.objects
        .select_related('product', 'created_by', 'approved_by')
        .prefetch_related('history')
    )
    serializer_class = PriceSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['product__name', 'product__sku']
    ordering_fields = ['price', 'valid_from', 'valid_until', 'created_at']

    def get_permissions(self):
        if self.action == 'create':
            return [IsAdmin()]
        if self.action in {'update', 'partial_update'}:
            return [IsManagerOrAdmin()]
        if self.action == 'destroy':
            return [IsAdmin()]
        return [IsSalesStaff()]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.query_params.get('current', '').lower() == 'true':
            today = timezone.localdate()
            qs = qs.filter(
                approval_status='APPROVED',
                valid_from__lte=today,
            ).filter(
                Q(valid_until__isnull=True) | Q(valid_until__gte=today)
            )
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def perform_update(self, serializer):
        instance = self.get_object()
        old_price = instance.price
        old_status = instance.approval_status
        new_status = serializer.validated_data.get(
            'approval_status', old_status
        )

        if new_status == 'APPROVED' and self.request.user.is_authenticated:
            instance = serializer.save(approved_by=self.request.user)
        else:
            instance = serializer.save()

        if old_price != instance.price:
            PriceHistory.objects.create(
                price=instance,
                old_price=old_price,
                new_price=instance.price,
                changed_by=self.request.user,
                reason='Price updated through Price Book',
            )
