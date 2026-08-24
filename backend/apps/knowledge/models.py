from django.conf import settings
from django.db import models
from apps.core.models import TimestampedModel
from apps.products.models import Product

class Document(TimestampedModel):
    STATUS_CHOICES = [
        ("UPLOADED", "Uploaded"), ("PROCESSING", "Processing"), ("INDEXED", "Indexed"),
        ("PUBLISHED", "Published"), ("ARCHIVED", "Archived"), ("FAILED", "Failed"),
    ]
    title = models.CharField(max_length=250)
    category = models.CharField(max_length=100)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name="documents")
    version = models.CharField(max_length=40, default="1.0")
    effective_date = models.DateField(null=True, blank=True)
    expiration_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="UPLOADED")
    file = models.FileField(upload_to="knowledge/")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    published_at = models.DateTimeField(null=True, blank=True)
