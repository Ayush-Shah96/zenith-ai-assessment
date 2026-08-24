from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import Department, Employee
from apps.customers.models import Customer, CustomerContact
from apps.inventory.models import Inventory, Warehouse
from apps.pricing.models import Price, PriceHistory
from apps.products.models import Product, ProductCategory
from apps.quotes.models import Quote, QuoteItem
from apps.sales.models import SalesActivity


PRODUCTS = [
    ('Acetone', 'SOL-001', 'Solvents', '67-64-1', 'C3H6O', '99.5%'),
    ('Toluene', 'SOL-002', 'Solvents', '108-88-3', 'C7H8', '99.5%'),
    ('Xylene', 'SOL-003', 'Solvents', '1330-20-7', 'C8H10', '99.0%'),
    ('Isopropyl Alcohol', 'SOL-004', 'Solvents', '67-63-0', 'C3H8O', '99.8%'),
    ('Methanol', 'SOL-005', 'Solvents', '67-56-1', 'CH4O', '99.8%'),
    ('Ethyl Acetate', 'SOL-006', 'Solvents', '141-78-6', 'C4H8O2', '99.5%'),
    ('Butyl Acetate', 'SOL-007', 'Solvents', '123-86-4', 'C6H12O2', '99.0%'),
    ('MEK', 'SOL-008', 'Solvents', '78-93-3', 'C4H8O', '99.5%'),
    ('Titanium Dioxide', 'PIG-001', 'Pigments', '13463-67-7', 'TiO2', '>=98%'),
    ('Calcium Carbonate', 'MIN-001', 'Minerals', '471-34-1', 'CaCO3', '>=99%'),
    ('Sodium Sulfate', 'MIN-002', 'Minerals', '7757-82-6', 'Na2SO4', '>=99%'),
    ('Citric Acid', 'ACD-001', 'Acids', '77-92-9', 'C6H8O7', '>=99.5%'),
    ('Acetic Acid', 'ACD-002', 'Acids', '64-19-7', 'C2H4O2', '>=99.5%'),
    ('Sodium Hydroxide', 'BAS-001', 'Bases', '1310-73-2', 'NaOH', '>=98%'),
    ('Potassium Hydroxide', 'BAS-002', 'Bases', '1310-58-3', 'KOH', '>=90%'),
    ('Ethylene Glycol', 'GLY-001', 'Glycols', '107-21-1', 'C2H6O2', '>=99%'),
    ('Propylene Glycol', 'GLY-002', 'Glycols', '57-55-6', 'C3H8O2', '>=99%'),
    ('n-Butanol', 'ALC-001', 'Alcohols', '71-36-3', 'C4H10O', '>=99%'),
    ('Cyclohexanone', 'KET-001', 'Ketones', '108-94-1', 'C6H10O', '>=99%'),
    ('N-Butyl Acetate', 'SOL-009', 'Solvents', '123-86-4', 'C6H12O2', '>=99%'),
]

CUSTOMERS = [
    ('Aster Coatings Pvt Ltd', 'Industrial Coatings'),
    ('Nova Resins India', 'Resins'),
    ('Vertex Adhesives', 'Adhesives'),
    ('Pinnacle Inks', 'Printing Inks'),
    ('Orion Polymers', 'Polymers'),
    ('BluePeak Chemicals', 'Specialty Chemicals'),
    ('Harbor Paints', 'Paints'),
    ('Urban Formulators', 'Formulation'),
    ('Cobalt Manufacturing', 'Manufacturing'),
    ('Summit Materials', 'Materials'),
]


class Command(BaseCommand):
    help = 'Seed Zenith AI with fictional, repeatable demonstration data.'

    def handle(self, *args, **options):
        today = timezone.localdate()
        now = timezone.now()

        admin_user, _ = User.objects.get_or_create(
            username='admin@zenith.local',
            defaults={'email': 'admin@zenith.local'},
        )
        admin_user.email = 'admin@zenith.local'
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.set_password('Admin123!')
        admin_user.save()

        manager_user, _ = User.objects.get_or_create(
            username='manager@zenith.local',
            defaults={'email': 'manager@zenith.local'},
        )
        manager_user.email = 'manager@zenith.local'
        manager_user.set_password('Manager123!')
        manager_user.save()

        sales_user, _ = User.objects.get_or_create(
            username='sales@zenith.local',
            defaults={'email': 'sales@zenith.local'},
        )
        sales_user.email = 'sales@zenith.local'
        sales_user.set_password('Sales123!')
        sales_user.save()

        sales_dept, _ = Department.objects.get_or_create(name='Sales')
        ops_dept, _ = Department.objects.get_or_create(name='Operations')

        manager_employee, _ = Employee.objects.update_or_create(
            user=manager_user,
            defaults={
                'employee_id': 'EMP-002',
                'full_name': 'Mira Shah',
                'department': sales_dept,
                'role': 'MANAGER',
                'phone': '+91-9000000002',
                'email': manager_user.email,
                'status': 'ACTIVE',
            },
        )

        Employee.objects.update_or_create(
            user=admin_user,
            defaults={
                'employee_id': 'EMP-001',
                'full_name': 'Aarav Mehta',
                'department': ops_dept,
                'role': 'ADMIN',
                'phone': '+91-9000000001',
                'email': admin_user.email,
                'status': 'ACTIVE',
            },
        )

        sales_employee, _ = Employee.objects.update_or_create(
            user=sales_user,
            defaults={
                'employee_id': 'EMP-003',
                'full_name': 'Rohan Kapoor',
                'department': sales_dept,
                'role': 'SALES',
                'phone': '+91-9000000003',
                'email': sales_user.email,
                'status': 'ACTIVE',
                'manager': manager_employee,
            },
        )

        category_descriptions = {
            'Solvents': 'Industrial solvent products.',
            'Pigments': 'Pigments and color-related raw materials.',
            'Minerals': 'Industrial mineral products.',
            'Acids': 'Industrial acid products.',
            'Bases': 'Industrial alkaline products.',
            'Glycols': 'Industrial glycol products.',
            'Alcohols': 'Industrial alcohol products.',
            'Ketones': 'Industrial ketone products.',
        }

        categories = {}
        for name, description in category_descriptions.items():
            categories[name], _ = ProductCategory.objects.update_or_create(
                name=name,
                defaults={'description': description},
            )

        products = []
        for name, sku, category, cas, formula, purity in PRODUCTS:
            product, _ = Product.objects.update_or_create(
                sku=sku,
                defaults={
                    'name': name,
                    'category': categories[category],
                    'cas_number': cas,
                    'chemical_formula': formula,
                    'molecular_weight': None,
                    'purity': purity,
                    'applications': 'Synthetic demo application data for internal workflow testing.',
                    'packaging': 'Drums / IBC / Tanker',
                    'unit': 'KG',
                    'supplier': 'Zenith Demo Supplier',
                    'country_of_origin': 'India',
                    'description': 'Fictional demonstration product record for Zenith AI.',
                    'is_active': True,
                },
            )
            products.append(product)

        west_hub, _ = Warehouse.objects.update_or_create(
            name='West Hub',
            defaults={'location': 'Mumbai'},
        )
        north_hub, _ = Warehouse.objects.update_or_create(
            name='North Hub',
            defaults={'location': 'Delhi NCR'},
        )
        warehouses = [west_hub, north_hub]

        for index, product in enumerate(products):
            price_value = Decimal('2500') + Decimal(index * 175)

            price, created = Price.objects.update_or_create(
                product=product,
                valid_from=today,
                defaults={
                    'price': price_value,
                    'currency': 'INR',
                    'unit': 'KG',
                    'minimum_quantity': Decimal('100'),
                    'maximum_quantity': Decimal('10000'),
                    'valid_until': today + timedelta(days=30),
                    'approval_status': 'APPROVED',
                    'created_by': admin_user,
                    'approved_by': manager_user,
                },
            )

            if created:
                PriceHistory.objects.create(
                    price=price,
                    old_price=None,
                    new_price=price_value,
                    changed_by=admin_user,
                    reason='Initial demo price',
                )
            else:
                if not price.history.filter(new_price=price_value).exists():
                    PriceHistory.objects.create(
                        price=price,
                        old_price=None,
                        new_price=price_value,
                        changed_by=admin_user,
                        reason='Seed data reconciliation',
                    )

            quantity = max(Decimal('0'), Decimal('6000') - Decimal(index * 125))
            Inventory.objects.update_or_create(
                product=product,
                warehouse=warehouses[index % len(warehouses)],
                defaults={
                    'quantity': quantity,
                    'unit': 'KG',
                    'minimum_stock': Decimal('1000'),
                },
            )

        cities = [
            ('Mumbai', 'Maharashtra'),
            ('Pune', 'Maharashtra'),
            ('Ahmedabad', 'Gujarat'),
            ('Vadodara', 'Gujarat'),
            ('Bengaluru', 'Karnataka'),
        ]

        customers = []
        for index, (company, industry) in enumerate(CUSTOMERS):
            city, state = cities[index % len(cities)]
            customer, _ = Customer.objects.update_or_create(
                company_name=company,
                defaults={
                    'industry': industry,
                    'address': f'Synthetic Demo Address {index + 1}',
                    'city': city,
                    'state': state,
                    'country': 'India',
                    'assigned_employee': sales_employee if index % 2 == 0 else manager_employee,
                    'status': 'ACTIVE',
                    'notes': 'Synthetic demo customer record.',
                },
            )

            CustomerContact.objects.update_or_create(
                customer=customer,
                name=f'Primary Contact {index + 1}',
                defaults={
                    'email': f'contact{index + 1}@demo-zenith.local',
                    'phone': f'+91-90000-{10000 + index}',
                    'title': 'Procurement Manager',
                    'is_primary': True,
                },
            )
            customers.append(customer)

        for index, customer in enumerate(customers):
            SalesActivity.objects.update_or_create(
                customer=customer,
                activity_type='FOLLOW_UP',
                defaults={
                    'employee': sales_employee,
                    'occurred_at': now - timedelta(days=index + 1),
                    'follow_up_at': now + timedelta(days=index - 2),
                    'status': 'OPEN' if index % 3 else 'PLANNED',
                    'notes': 'Synthetic demo follow-up.',
                },
            )

        for index, customer in enumerate(customers[:5]):
            SalesActivity.objects.update_or_create(
                customer=customer,
                activity_type='CALL',
                defaults={
                    'employee': sales_employee,
                    'occurred_at': now - timedelta(days=index + 2),
                    'follow_up_at': now + timedelta(days=3),
                    'status': 'DONE',
                    'notes': 'Synthetic demo customer call.',
                },
            )

        statuses = ['DRAFT', 'PENDING_REVIEW', 'APPROVED', 'SENT', 'DRAFT']
        for index, customer in enumerate(customers[:5]):
            quote, _ = Quote.objects.update_or_create(
                quote_number=f'ZEN-Q-2026-{index + 1:04d}',
                defaults={
                    'customer': customer,
                    'created_by': sales_user,
                    'status': statuses[index],
                    'delivery_terms': 'Ex-warehouse',
                    'payment_terms': '30 days',
                    'notes': 'Synthetic demo quote.',
                },
            )

            item_defaults = {
                'product': products[index],
                'quantity': Decimal('1000'),
                'unit': 'KG',
                'unit_price': Price.objects.filter(
                    product=products[index],
                    approval_status='APPROVED',
                ).order_by('-valid_from').values_list('price', flat=True).first() or Decimal('2500'),
                'packaging': 'Drums',
            }
            QuoteItem.objects.update_or_create(
                quote=quote,
                product=products[index],
                defaults=item_defaults,
            )

        self.stdout.write(self.style.SUCCESS('Zenith AI demo data seeded successfully.'))
        self.stdout.write(f'Products: {Product.objects.count()}')
        self.stdout.write(f'Customers: {Customer.objects.count()}')
        self.stdout.write(f'Prices: {Price.objects.count()}')
        self.stdout.write(f'Inventory: {Inventory.objects.count()}')
        self.stdout.write(f'Quotes: {Quote.objects.count()}')
        self.stdout.write(f'Activities: {SalesActivity.objects.count()}')
