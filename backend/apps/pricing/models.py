from django.conf import settings
from django.db import models
from apps.core.models import TimestampedModel
from apps.products.models import Product

class Price(TimestampedModel):
    APPROVAL_CHOICES = [("PENDING", "Pending"), ("APPROVED", "Approved"), ("REJECTED", "Rejected")]
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="prices")
    price = models.DecimalField(max_digits=18, decimal_places=2)
    currency = models.CharField(max_length=10, default="INR")
    unit = models.CharField(max_length=30, default="KG")
    minimum_quantity = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    maximum_quantity = models.DecimalField(max_digits=18, decimal_places=3, null=True, blank=True)
    valid_from = models.DateField()
    valid_until = models.DateField(null=True, blank=True)
    approval_status = models.CharField(max_length=20, choices=APPROVAL_CHOICES, default="PENDING")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="prices_created")
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="prices_approved")

class PriceHistory(TimestampedModel):
    price = models.ForeignKey(Price, on_delete=models.CASCADE, related_name="history")
    old_price = models.DecimalField(max_digits=18, decimal_places=2, null=True, blank=True)
    new_price = models.DecimalField(max_digits=18, decimal_places=2)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    reason = models.CharField(max_length=250, blank=True)
