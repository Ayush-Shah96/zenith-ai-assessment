from django.db import transaction
from django.db.models import Q
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Quote, QuoteItem
from .serializers import QuoteSerializer, QuoteItemSerializer
from apps.core.permissions import IsSalesStaff, IsManagerOrAdmin

class QuoteViewSet(ModelViewSet):
    queryset = Quote.objects.select_related("customer", "created_by").prefetch_related("items__product")
    serializer_class = QuoteSerializer
    search_fields = ["quote_number", "customer__company_name", "status"]

    def get_permissions(self):
        if self.action in {"approve", "reject"}:
            return [IsManagerOrAdmin()]
        return [IsSalesStaff()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        quote = self.get_object()
        if quote.status != "DRAFT":
            return Response({"detail": "Only draft quotes can be submitted."}, status=400)
        quote.status = "PENDING_REVIEW"
        quote.save(update_fields=["status", "updated_at"])
        return Response(QuoteSerializer(quote).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        quote = self.get_object()
        if quote.status != "PENDING_REVIEW":
            return Response({"detail": "Quote must be pending review."}, status=400)
        quote.status = "APPROVED"
        quote.save(update_fields=["status", "updated_at"])
        return Response(QuoteSerializer(quote).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        quote = self.get_object()
        if quote.status != "PENDING_REVIEW":
            return Response({"detail": "Quote must be pending review."}, status=400)
        quote.status = "REJECTED"
        quote.save(update_fields=["status", "updated_at"])
        return Response(QuoteSerializer(quote).data)

    @action(detail=True, methods=["post"])
    def add_item(self, request, pk=None):
        quote = self.get_object()
        if quote.status != "DRAFT":
            return Response({"detail": "Items can only be added to drafts."}, status=400)
        serializer = QuoteItemSerializer(data={**request.data, "quote": quote.id})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)
