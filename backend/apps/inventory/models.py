from django.db import models
from apps.core.models import TimestampedModel
from apps.products.models import Product

class Warehouse(TimestampedModel):
    name = models.CharField(max_length=150, unique=True)
    location = models.CharField(max_length=200)

class Inventory(TimestampedModel):
    STATUS_CHOICES = [("HEALTHY", "Healthy"), ("LOW", "Low"), ("OUT", "Out of Stock")]
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="inventory_records")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, related_name="inventory_records")
    quantity = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    unit = models.CharField(max_length=30, default="KG")
    minimum_stock = models.DecimalField(max_digits=18, decimal_places=3, default=0)

    @property
    def stock_status(self):
        if self.quantity <= 0:
            return "OUT"
        if self.quantity < self.minimum_stock:
            return "LOW"
        return "HEALTHY"
