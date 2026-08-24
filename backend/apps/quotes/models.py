from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.customers.models import Customer
from apps.products.models import Product


class Quote(TimestampedModel):
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('PENDING_REVIEW', 'Pending Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('SENT', 'Sent'),
    ]

    quote_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='quotes')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='quotes_created',
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    delivery_terms = models.CharField(max_length=250, blank=True)
    payment_terms = models.CharField(max_length=250, blank=True)
    notes = models.TextField(blank=True)

    @property
    def total_amount(self):
        return sum(
            (item.quantity * item.unit_price for item in self.items.all()),
            Decimal('0.00'),
        )


class QuoteItem(TimestampedModel):
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='quote_items',
    )
    quantity = models.DecimalField(max_digits=18, decimal_places=3)
    unit = models.CharField(max_length=30, default='KG')
    unit_price = models.DecimalField(max_digits=18, decimal_places=2)
    packaging = models.CharField(max_length=120, blank=True)
