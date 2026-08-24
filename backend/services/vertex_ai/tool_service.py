from decimal import Decimal

from django.db.models import Q
from django.utils import timezone

from apps.customers.models import Customer
from apps.inventory.models import Inventory
from apps.pricing.models import Price
from apps.products.models import Product


class BusinessToolService:
    """Authoritative business-data functions exposed to AI orchestration."""

    @staticmethod
    def search_products(query: str):
        query = (query or '').strip()
        if not query:
            return []

        qs = (
            Product.objects
            .filter(is_active=True)
            .filter(
                Q(name__icontains=query)
                | Q(sku__icontains=query)
                | Q(cas_number__icontains=query)
            )[:20]
        )
        return list(
            qs.values(
                'id',
                'name',
                'sku',
                'category__name',
                'purity',
                'unit',
            )
        )

    @staticmethod
    def resolve_product(query: str):
        query = (query or '').strip()
        if not query:
            return None

        exact = Product.objects.filter(
            is_active=True,
            sku__iexact=query,
        ).first()
        if exact:
            return exact

        exact = Product.objects.filter(
            is_active=True,
            name__iexact=query,
        ).first()
        if exact:
            return exact

        return Product.objects.filter(
            is_active=True,
            name__icontains=query,
        ).order_by('name').first()

    @staticmethod
    def get_product(product_id: int):
        product = Product.objects.get(id=product_id)
        return {
            'id': product.id,
            'name': product.name,
            'sku': product.sku,
            'cas_number': product.cas_number,
            'purity': product.purity,
            'applications': product.applications,
            'packaging': product.packaging,
            'unit': product.unit,
        }

    @staticmethod
    def get_product_price(product_id: int, quantity=None):
        today = timezone.localdate()
        qs = Price.objects.filter(
            product_id=product_id,
            approval_status='APPROVED',
            valid_from__lte=today,
        ).filter(
            Q(valid_until__isnull=True) | Q(valid_until__gte=today)
        )

        if quantity is not None:
            quantity = Decimal(str(quantity))
            qs = qs.filter(minimum_quantity__lte=quantity).filter(
                Q(maximum_quantity__isnull=True) | Q(maximum_quantity__gte=quantity)
            )

        price = qs.order_by('-valid_from', '-updated_at').first()
        if not price:
            return {'found': False}

        return {
            'found': True,
            'price_id': price.id,
            'product_id': product_id,
            'price': str(price.price),
            'currency': price.currency,
            'unit': price.unit,
            'minimum_quantity': str(price.minimum_quantity),
            'maximum_quantity': (
                str(price.maximum_quantity)
                if price.maximum_quantity is not None
                else None
            ),
            'valid_from': price.valid_from.isoformat(),
            'valid_until': (
                price.valid_until.isoformat()
                if price.valid_until
                else None
            ),
        }

    @staticmethod
    def get_inventory(product_id: int):
        rows = (
            Inventory.objects
            .select_related('warehouse')
            .filter(product_id=product_id)
        )
        return [
            {
                'warehouse': row.warehouse.name,
                'location': row.warehouse.location,
                'quantity': str(row.quantity),
                'unit': row.unit,
                'minimum_stock': str(row.minimum_stock),
                'status': row.stock_status,
            }
            for row in rows
        ]

    @staticmethod
    def search_customers(query: str):
        query = (query or '').strip()
        if not query:
            return []

        qs = Customer.objects.filter(
            Q(company_name__icontains=query)
            | Q(city__icontains=query)
        )[:20]

        return list(
            qs.values(
                'id',
                'company_name',
                'industry',
                'city',
                'status',
            )
        )
