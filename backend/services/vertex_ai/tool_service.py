import re
from decimal import Decimal

from django.db.models import Q
from django.utils import timezone

from apps.customers.models import Customer
from apps.inventory.models import Inventory
from apps.pricing.models import Price
from apps.products.models import Product


class BusinessToolService:
    """
    Authoritative business-data functions used by Zenith AI.

    These methods read directly from Django models/database.
    Gemini is never the source of truth for these values.
    """

    @staticmethod
    def search_products(query: str):
        """
        Search the product catalogue.

        Used for normal catalogue searching/product matching.
        """

        query = (query or "").strip()

        if not query:
            return []

        return list(
            Product.objects
            .filter(is_active=True)
            .filter(
                Q(name__icontains=query)
                | Q(sku__icontains=query)
                | Q(cas_number__icontains=query)
                | Q(description__icontains=query)
                | Q(applications__icontains=query)
            )
            .order_by("name")[:20]
            .values(
                "id",
                "name",
                "sku",
                "category__name",
                "purity",
                "unit",
                "cas_number",
            )
        )

    @staticmethod
    def resolve_product(query: str):
        """
        Resolve a single explicit product identifier.

        Matching order:

        1. Exact SKU
        2. Exact product name
        3. Reasonably specific partial name/SKU

        Very short fragments are rejected to avoid errors such as:

            "is" -> Isopropyl Alcohol

        when the user actually asked about another product.
        """

        query = (query or "").strip()

        if not query:
            return None

        # Exact SKU
        product = (
            Product.objects
            .filter(
                is_active=True,
                sku__iexact=query,
            )
            .first()
        )

        if product:
            return product

        # Exact product name
        product = (
            Product.objects
            .filter(
                is_active=True,
                name__iexact=query,
            )
            .first()
        )

        if product:
            return product

        # Reject tiny fragments.
        if len(query) < 4:
            return None

        candidates = list(
            Product.objects
            .filter(is_active=True)
            .filter(
                Q(name__icontains=query)
                | Q(sku__icontains=query)
            )
            .order_by("name")[:10]
        )

        # Only return a fuzzy match when it is unambiguous.
        if len(candidates) == 1:
            return candidates[0]

        return None

    @staticmethod
    def find_product_in_text(message: str):
        """
        Find an actual catalogue product mentioned inside a natural-language
        user request.

        Example:

            "How many quantity of Xylene is present in Inventory?"

        resolves to:

            Xylene

        and NOT:

            Isopropyl Alcohol

        The old implementation used arbitrary sentence fragments with
        icontains(), which could accidentally resolve common words such as
        "is" to unrelated products.
        """

        message = (message or "").strip()

        if not message:
            return None

        products = list(
            Product.objects
            .filter(is_active=True)
            .values(
                "id",
                "name",
                "sku",
                "cas_number",
            )
        )

        matches = []

        for product in products:
            identifiers = [
                product["name"],
                product["sku"],
                product["cas_number"],
            ]

            for identifier in identifiers:
                identifier = (
                    identifier or ""
                ).strip()

                if not identifier:
                    continue

                # Escape catalogue values so they are treated literally.
                escaped = re.escape(identifier)

                # Word boundaries prevent accidental substring matches.
                pattern = (
                    rf"(?<!\w)"
                    rf"{escaped}"
                    rf"(?!\w)"
                )

                if re.search(
                    pattern,
                    message,
                    flags=re.IGNORECASE,
                ):
                    matches.append(
                        (
                            len(identifier),
                            product,
                        )
                    )
                    break

        if not matches:
            return None

        # Longest/specific identifier wins.
        matches.sort(
            key=lambda item: (
                -item[0],
                item[1]["name"].lower(),
            )
        )

        product_id = matches[0][1]["id"]

        return (
            Product.objects
            .filter(
                id=product_id,
                is_active=True,
            )
            .first()
        )

    @staticmethod
    def get_product(product_id: int):
        """
        Return authoritative product information.
        """

        product = (
            Product.objects
            .filter(
                id=product_id,
                is_active=True,
            )
            .select_related("category")
            .first()
        )

        if not product:
            raise Product.DoesNotExist(
                f"Product {product_id} does not exist."
            )

        return {
            "id": product.id,
            "name": product.name,
            "sku": product.sku,
            "category": (
                product.category.name
                if product.category
                else None
            ),
            "cas_number": product.cas_number,
            "chemical_formula": product.chemical_formula,
            "molecular_weight": (
                str(product.molecular_weight)
                if product.molecular_weight is not None
                else None
            ),
            "purity": product.purity,
            "applications": product.applications,
            "packaging": product.packaging,
            "unit": product.unit,
            "supplier": product.supplier,
            "country_of_origin": product.country_of_origin,
            "description": product.description,
        }

    @staticmethod
    def get_product_price(
        product_id: int,
        quantity=None,
    ):
        """
        Return the currently valid approved price.

        Current means:

            approval_status = APPROVED
            valid_from <= today
            valid_until is null OR valid_until >= today

        When quantity is supplied, the quantity tier is also enforced.
        """

        today = timezone.localdate()

        queryset = (
            Price.objects
            .filter(
                product_id=product_id,
                approval_status="APPROVED",
                valid_from__lte=today,
            )
            .filter(
                Q(valid_until__isnull=True)
                | Q(valid_until__gte=today)
            )
        )

        if quantity is not None:
            quantity = Decimal(str(quantity))

            queryset = (
                queryset
                .filter(
                    minimum_quantity__lte=quantity
                )
                .filter(
                    Q(maximum_quantity__isnull=True)
                    | Q(maximum_quantity__gte=quantity)
                )
            )

        price = (
            queryset
            .order_by(
                "-valid_from",
                "-updated_at",
                "-id",
            )
            .first()
        )

        if not price:
            return {
                "found": False,
            }

        return {
            "found": True,
            "price_id": price.id,
            "product_id": product_id,
            "price": str(price.price),
            "currency": price.currency,
            "unit": price.unit,
            "minimum_quantity": str(
                price.minimum_quantity
            ),
            "maximum_quantity": (
                str(price.maximum_quantity)
                if price.maximum_quantity is not None
                else None
            ),
            "valid_from": (
                price.valid_from.isoformat()
            ),
            "valid_until": (
                price.valid_until.isoformat()
                if price.valid_until
                else None
            ),
            "approval_status": (
                price.approval_status
            ),
        }

    @staticmethod
    def get_inventory(product_id: int):
        """
        Return authoritative inventory by warehouse.
        """

        rows = (
            Inventory.objects
            .select_related(
                "warehouse",
                "product",
            )
            .filter(
                product_id=product_id,
                product__is_active=True,
            )
            .order_by(
                "warehouse__name",
            )
        )

        return [
            {
                "warehouse": row.warehouse.name,
                "location": row.warehouse.location,
                "quantity": str(row.quantity),
                "unit": row.unit,
                "minimum_stock": str(
                    row.minimum_stock
                ),
                "status": row.stock_status,
            }
            for row in rows
        ]

    @staticmethod
    def search_customers(query: str):
        """
        Search customers available to the authenticated business workflow.
        """

        query = (query or "").strip()

        if not query:
            return []

        return list(
            Customer.objects
            .filter(
                Q(
                    company_name__icontains=query
                )
                | Q(
                    city__icontains=query
                )
                | Q(
                    industry__icontains=query
                )
            )
            .order_by("company_name")[:20]
            .values(
                "id",
                "company_name",
                "industry",
                "city",
                "state",
                "country",
                "status",
            )
        )