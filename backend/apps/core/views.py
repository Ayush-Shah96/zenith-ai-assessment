from django.db.models import Count, Sum
from rest_framework.views import APIView
from rest_framework.response import Response

from apps.core.permissions import IsSalesStaff
from apps.products.models import Product
from apps.customers.models import Customer
from apps.quotes.models import Quote
from apps.sales.models import SalesActivity


class DashboardView(APIView):
    permission_classes = [IsSalesStaff]

    def get(self, request):
        open_quotes = (
            Quote.objects
            .exclude(status__in=["APPROVED", "REJECTED", "SENT"])
            .count()
        )

        active_customers = (
            Customer.objects
            .filter(status="ACTIVE")
            .count()
        )

        followups_due = (
            SalesActivity.objects
            .filter(
                activity_type="FOLLOW_UP",
                status__in=["PLANNED", "OPEN"],
            )
            .count()
        )

        active_products = (
            Product.objects
            .filter(is_active=True)
            .count()
        )

        monthly_sales = (
            Quote.objects
            .filter(status="SENT")
            .aggregate(total=Sum("items__quantity"))
        )

        top_products = list(
            Product.objects
            .filter(is_active=True)
            .annotate(
                quote_count=Count("quote_items")
            )
            .order_by("-quote_count", "name")[:5]
            .values(
                "id",
                "name",
                "sku",
                "quote_count",
            )
        )

        recent_activities = list(
            SalesActivity.objects
            .select_related("customer", "employee")
            .order_by("-occurred_at")[:6]
            .values(
                "id",
                "activity_type",
                "status",
                "occurred_at",
                "notes",
                "customer__company_name",
            )
        )

        return Response(
            {
                "monthly_sales": float(
                    monthly_sales["total"] or 0
                ),
                "active_customers": active_customers,
                "open_quotes": open_quotes,
                "followups_due": followups_due,
                "active_products": active_products,
                "top_products": top_products,
                "recent_activities": recent_activities,
            }
        )