from django.db import models
from apps.core.models import TimestampedModel

class ProductCategory(TimestampedModel):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Product(TimestampedModel):
    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=80, unique=True)
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT, related_name="products")
    cas_number = models.CharField(max_length=80, blank=True)
    chemical_formula = models.CharField(max_length=100, blank=True)
    molecular_weight = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    purity = models.CharField(max_length=80, blank=True)
    applications = models.TextField(blank=True)
    packaging = models.CharField(max_length=120, blank=True)
    unit = models.CharField(max_length=30, default="KG")
    supplier = models.CharField(max_length=160, blank=True)
    country_of_origin = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.sku})"
