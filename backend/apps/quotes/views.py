from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.core.permissions import IsManagerOrAdmin, IsSalesStaff

from .models import Quote
from .serializers import QuoteItemSerializer, QuoteSerializer


class QuoteViewSet(ModelViewSet):
    queryset = Quote.objects.select_related(
        'customer', 'created_by'
    ).prefetch_related('items__product')
    serializer_class = QuoteSerializer
    search_fields = ['quote_number', 'customer__company_name', 'status']

    def get_permissions(self):
        if self.action in {'approve', 'reject'}:
            return [IsManagerOrAdmin()]
        return [IsSalesStaff()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        # All authorized sales users may view quotes. Mutation rules below
        # enforce the commercial workflow.
        return qs

    def perform_create(self, serializer):
        serializer.save(
            created_by=self.request.user,
            status='DRAFT',
        )

    def perform_update(self, serializer):
        quote = self.get_object()
        if quote.status != 'DRAFT':
            from rest_framework.exceptions import ValidationError
            raise ValidationError(
                {'detail': 'Only draft quotes can be edited.'}
            )
        serializer.save()

    def perform_destroy(self, instance):
        if instance.status != 'DRAFT':
            from rest_framework.exceptions import ValidationError
            raise ValidationError(
                {'detail': 'Only draft quotes can be deleted.'}
            )
        instance.delete()

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        quote = self.get_object()
        if quote.status != 'DRAFT':
            return Response(
                {'detail': 'Only draft quotes can be submitted.'},
                status=400,
            )
        quote.status = 'PENDING_REVIEW'
        quote.save(update_fields=['status', 'updated_at'])
        return Response(QuoteSerializer(quote).data)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        quote = self.get_object()
        if quote.status != 'PENDING_REVIEW':
            return Response(
                {'detail': 'Quote must be pending review.'},
                status=400,
            )
        quote.status = 'APPROVED'
        quote.save(update_fields=['status', 'updated_at'])
        return Response(QuoteSerializer(quote).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        quote = self.get_object()
        if quote.status != 'PENDING_REVIEW':
            return Response(
                {'detail': 'Quote must be pending review.'},
                status=400,
            )
        quote.status = 'REJECTED'
        quote.save(update_fields=['status', 'updated_at'])
        return Response(QuoteSerializer(quote).data)

    @action(detail=True, methods=['post'])
    def add_item(self, request, pk=None):
        quote = self.get_object()
        if quote.status != 'DRAFT':
            return Response(
                {'detail': 'Items can only be added to drafts.'},
                status=400,
            )

        payload = request.data.copy()
        payload['quote'] = quote.id
        serializer = QuoteItemSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)
