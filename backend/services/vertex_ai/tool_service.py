from decimal import Decimal
from django.db.models import Q
from apps.products.models import Product
from apps.customers.models import Customer
from apps.pricing.models import Price
from apps.inventory.models import Inventory

class BusinessToolService:
    """
    Authoritative business tools callable by AI orchestration.

    These functions read Django/SQLite data directly. They are the source of
    truth for structured business facts.
    """

    @staticmethod
    def search_products(query: str):
        qs = Product.objects.filter(is_active=True).filter(
            Q(name__icontains=query) |
            Q(sku__icontains=query) |
            Q(cas_number__icontains=query)
        )[:20]
        return list(qs.values("id", "name", "sku", "category__name", "purity", "unit"))

    @staticmethod
    def get_product(product_id: int):
        product = Product.objects.get(id=product_id)
        return {
            "id": product.id,
            "name": product.name,
            "sku": product.sku,
            "cas_number": product.cas_number,
            "purity": product.purity,
            "applications": product.applications,
            "packaging": product.packaging,
            "unit": product.unit,
        }

    @staticmethod
    def get_product_price(product_id: int, quantity=None):
        qs = Price.objects.filter(
            product_id=product_id,
            approval_status="APPROVED",
        ).order_by("-valid_from")
        if quantity is not None:
            qs = qs.filter(minimum_quantity__lte=Decimal(str(quantity))).filter(
                Q(maximum_quantity__isnull=True) | Q(maximum_quantity__gte=Decimal(str(quantity)))
            )
        price = qs.first()
        if not price:
            return {"found": False}
        return {
            "found": True,
            "price_id": price.id,
            "product_id": product_id,
            "price": str(price.price),
            "currency": price.currency,
            "unit": price.unit,
            "minimum_quantity": str(price.minimum_quantity),
            "maximum_quantity": str(price.maximum_quantity) if price.maximum_quantity is not None else None,
            "valid_from": price.valid_from.isoformat(),
            "valid_until": price.valid_until.isoformat() if price.valid_until else None,
        }

    @staticmethod
    def get_inventory(product_id: int):
        rows = Inventory.objects.select_related("warehouse").filter(product_id=product_id)
        return [
            {
                "warehouse": r.warehouse.name,
                "location": r.warehouse.location,
                "quantity": str(r.quantity),
                "unit": r.unit,
                "minimum_stock": str(r.minimum_stock),
                "status": r.stock_status,
            }
            for r in rows
        ]

    @staticmethod
    def search_customers(query: str):
        qs = Customer.objects.filter(
            Q(company_name__icontains=query) | Q(city__icontains=query)
        )[:20]
        return list(qs.values("id", "company_name", "industry", "city", "status"))
