from decimal import Decimal

from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsSalesStaff
from apps.customers.models import Customer
from apps.products.models import Product
from apps.quotes.models import Quote, QuoteItem
from apps.sales.models import SalesActivity


class DashboardView(APIView):
    permission_classes = [IsSalesStaff]

    def get(self, request):
        today = timezone.localdate()
        month_start = today.replace(day=1)

        open_quotes = Quote.objects.exclude(
            status__in=['APPROVED', 'REJECTED', 'SENT']
        ).count()

        active_customers = Customer.objects.filter(status='ACTIVE').count()
        active_products = Product.objects.filter(is_active=True).count()

        followups_due = SalesActivity.objects.filter(
            activity_type='FOLLOW_UP',
            status__in=['PLANNED', 'OPEN'],
            follow_up_at__isnull=False,
            follow_up_at__date__lte=today,
        ).count()

        line_total = ExpressionWrapper(
            F('quantity') * F('unit_price'),
            output_field=DecimalField(max_digits=22, decimal_places=2),
        )

        monthly_sales = QuoteItem.objects.filter(
            quote__status='SENT',
            quote__updated_at__date__gte=month_start,
            quote__updated_at__date__lte=today,
        ).aggregate(total=Coalesce(Sum(line_total), Decimal('0.00')))['total']

        top_products = list(
            Product.objects.filter(is_active=True)
            .annotate(quote_count=Count('quote_items'))
            .order_by('-quote_count', 'name')[:5]
            .values('id', 'name', 'sku', 'quote_count')
        )

        recent_activities = list(
            SalesActivity.objects.select_related('customer', 'employee')
            .order_by('-occurred_at')[:6]
            .values(
                'id',
                'activity_type',
                'status',
                'occurred_at',
                'notes',
                'customer__company_name',
            )
        )

        return Response({
            'monthly_sales': float(monthly_sales or 0),
            'active_customers': active_customers,
            'open_quotes': open_quotes,
            'followups_due': followups_due,
            'active_products': active_products,
            'top_products': top_products,
            'recent_activities': recent_activities,
        })
