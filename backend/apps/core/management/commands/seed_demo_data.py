from datetime import date, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.accounts.models import Department, Employee
from apps.products.models import Product, ProductCategory
from apps.customers.models import Customer, CustomerContact
from apps.pricing.models import Price, PriceHistory
from apps.inventory.models import Warehouse, Inventory
from apps.sales.models import SalesActivity
from apps.quotes.models import Quote, QuoteItem

PRODUCTS = [
    ("Acetone", "SOL-001", "Solvents", "67-64-1", "C3H6O", "99.5%"),
    ("Toluene", "SOL-002", "Solvents", "108-88-3", "C7H8", "99.5%"),
    ("Xylene", "SOL-003", "Solvents", "1330-20-7", "C8H10", "99.0%"),
    ("Isopropyl Alcohol", "SOL-004", "Solvents", "67-63-0", "C3H8O", "99.8%"),
    ("Methanol", "SOL-005", "Solvents", "67-56-1", "CH4O", "99.8%"),
    ("Ethyl Acetate", "SOL-006", "Solvents", "141-78-6", "C4H8O2", "99.5%"),
    ("Butyl Acetate", "SOL-007", "Solvents", "123-86-4", "C6H12O2", "99.0%"),
    ("MEK", "SOL-008", "Solvents", "78-93-3", "C4H8O", "99.5%"),
    ("Titanium Dioxide", "PIG-001", "Pigments", "13463-67-7", "TiO2", ">=98%"),
    ("Calcium Carbonate", "MIN-001", "Minerals", "471-34-1", "CaCO3", ">=99%"),
    ("Sodium Sulfate", "MIN-002", "Minerals", "7757-82-6", "Na2SO4", ">=99%"),
    ("Citric Acid", "ACD-001", "Acids", "77-92-9", "C6H8O7", ">=99.5%"),
    ("Acetic Acid", "ACD-002", "Acids", "64-19-7", "C2H4O2", ">=99.5%"),
    ("Sodium Hydroxide", "BAS-001", "Bases", "1310-73-2", "NaOH", ">=98%"),
    ("Potassium Hydroxide", "BAS-002", "Bases", "1310-58-3", "KOH", ">=90%"),
    ("Ethylene Glycol", "GLY-001", "Glycols", "107-21-1", "C2H6O2", ">=99%"),
    ("Propylene Glycol", "GLY-002", "Glycols", "57-55-6", "C3H8O2", ">=99%"),
    ("n-Butanol", "ALC-001", "Alcohols", "71-36-3", "C4H10O", ">=99%"),
    ("Cyclohexanone", "KET-001", "Ketones", "108-94-1", "C6H10O", ">=99%"),
    ("N-Butyl Acetate", "SOL-009", "Solvents", "123-86-4", "C6H12O2", ">=99%"),
]

class Command(BaseCommand):
    help = "Seed Zenith AI with fictional demonstration data."

    def handle(self, *args, **kwargs):
        admin, _ = User.objects.get_or_create(
            username="admin@zenith.local",
            defaults={"email": "admin@zenith.local", "is_staff": True, "is_superuser": True},
        )
        admin.set_password("Admin123!")
        admin.save()

        sales_user, _ = User.objects.get_or_create(
            username="sales@zenith.local",
            defaults={"email": "sales@zenith.local"},
        )
        sales_user.set_password("Sales123!")
        sales_user.save()

        manager_user, _ = User.objects.get_or_create(
            username="manager@zenith.local",
            defaults={"email": "manager@zenith.local"},
        )
        manager_user.set_password("Manager123!")
        manager_user.save()

        sales_dept, _ = Department.objects.get_or_create(name="Sales")
        ops_dept, _ = Department.objects.get_or_create(name="Operations")

        admin_emp, _ = Employee.objects.update_or_create(
            user=admin,
            defaults={
                "employee_id": "EMP-001", "full_name": "Aarav Mehta",
                "department": ops_dept, "role": "ADMIN", "status": "ACTIVE",
                "email": admin.email
            }
        )
        manager_emp, _ = Employee.objects.update_or_create(
            user=manager_user,
            defaults={
                "employee_id": "EMP-002", "full_name": "Mira Shah",
                "department": sales_dept, "role": "MANAGER", "status": "ACTIVE",
                "email": manager_user.email
            }
        )
        sales_emp, _ = Employee.objects.update_or_create(
            user=sales_user,
            defaults={
                "employee_id": "EMP-003", "full_name": "Rohan Kapoor",
                "department": sales_dept, "role": "SALES", "status": "ACTIVE",
                "email": sales_user.email, "manager": manager_emp
            }
        )

        categories = {}
        for name in {p[2] for p in PRODUCTS}:
            categories[name], _ = ProductCategory.objects.get_or_create(name=name)

        products = []
        for name, sku, cat, cas, formula, purity in PRODUCTS:
            product, _ = Product.objects.update_or_create(
                sku=sku,
                defaults={
                    "name": name,
                    "category": categories[cat],
                    "cas_number": cas,
                    "chemical_formula": formula,
                    "purity": purity,
                    "applications": "Synthetic demo application data for coatings, adhesives, industrial processing and formulation workflows.",
                    "packaging": "Drums / IBC / Tanker",
                    "unit": "KG",
                    "supplier": "Zenith Demo Supplier",
                    "country_of_origin": "India",
                    "description": "Fictional demonstration product record for Zenith AI.",
                    "is_active": True,
                }
            )
            products.append(product)

        warehouses = [
            Warehouse.objects.get_or_create(name="West Hub", defaults={"location": "Mumbai"})[0],
            Warehouse.objects.get_or_create(name="North Hub", defaults={"location": "Delhi NCR"})[0],
        ]

        for idx, product in enumerate(products):
            base = Decimal("2500") + Decimal(idx * 175)
            price, created = Price.objects.update_or_create(
                product=product,
                valid_from=date.today(),
                defaults={
                    "price": base,
                    "currency": "INR",
                    "unit": "KG",
                    "minimum_quantity": Decimal("100"),
                    "maximum_quantity": Decimal("10000"),
                    "valid_until": date.today() + timedelta(days=30),
                    "approval_status": "APPROVED",
                    "created_by": admin,
                    "approved_by": manager_user,
                }
            )
            if created:
                PriceHistory.objects.create(
                    price=price,
                    old_price=None,
                    new_price=base,
                    changed_by=admin,
                    reason="Initial demo price",
                )

            Inventory.objects.update_or_create(
                product=product,
                warehouse=warehouses[idx % len(warehouses)],
                defaults={
                    "quantity": Decimal("6000") - Decimal(idx * 125),
                    "unit": "KG",
                    "minimum_stock": Decimal("1000"),
                }
            )

        customer_names = [
            ("Aster Coatings Pvt Ltd", "Industrial Coatings"),
            ("Nova Resins India", "Resins"),
            ("Vertex Adhesives", "Adhesives"),
            ("Pinnacle Inks", "Printing Inks"),
            ("Orion Polymers", "Polymers"),
            ("BluePeak Chemicals", "Specialty Chemicals"),
            ("Harbor Paints", "Paints"),
            ("Urban Formulators", "Formulation"),
            ("Cobalt Manufacturing", "Manufacturing"),
            ("Summit Materials", "Materials"),
        ]

        customers = []
        for idx, (company, industry) in enumerate(customer_names):
            customer, _ = Customer.objects.update_or_create(
                company_name=company,
                defaults={
                    "industry": industry,
                    "city": ["Mumbai", "Pune", "Ahmedabad", "Vadodara", "Bengaluru"][idx % 5],
                    "state": "Maharashtra" if idx % 2 == 0 else "Gujarat",
                    "country": "India",
                    "assigned_employee": sales_emp if idx % 2 == 0 else manager_emp,
                    "status": "ACTIVE",
                    "notes": "Synthetic demo customer record.",
                }
            )
            CustomerContact.objects.update_or_create(
                customer=customer,
                name=f"Primary Contact {idx+1}",
                defaults={
                    "email": f"contact{idx+1}@demo-zenith.local",
                    "phone": f"+91-90000-{10000+idx}",
                    "title": "Procurement Manager",
                    "is_primary": True,
                },
            )
            customers.append(customer)

        for idx, customer in enumerate(customers[:8]):
            SalesActivity.objects.get_or_create(
                customer=customer,
                activity_type="FOLLOW_UP",
                defaults={
                    "employee": sales_emp,
                    "occurred_at": __import__("django.utils.timezone").utils.timezone.now() - timedelta(days=idx),
                    "follow_up_at": __import__("django.utils.timezone").utils.timezone.now() + timedelta(days=(idx % 5) - 1),
                    "status": "OPEN" if idx % 3 else "PLANNED",
                    "notes": "Synthetic demo follow-up.",
                }
            )

        for idx, customer in enumerate(customers[:5]):
            quote, _ = Quote.objects.get_or_create(
                quote_number=f"ZEN-Q-{2026:04d}-{idx+1:04d}",
                defaults={
                    "customer": customer,
                    "created_by": sales_user,
                    "status": ["DRAFT", "PENDING_REVIEW", "APPROVED", "SENT", "DRAFT"][idx],
                    "delivery_terms": "Ex-warehouse",
                    "payment_terms": "30 days",
                    "notes": "Synthetic demo quote.",
                }
            )
            if not quote.items.exists():
                product = products[idx]
                price = Price.objects.filter(product=product, approval_status="APPROVED").order_by("-valid_from").first()
                QuoteItem.objects.create(
                    quote=quote,
                    product=product,
                    quantity=Decimal("1000"),
                    unit="KG",
                    unit_price=price.price if price else Decimal("2500"),
                    packaging="Drums",
                )

        self.stdout.write(self.style.SUCCESS("Zenith AI demo data seeded successfully."))
