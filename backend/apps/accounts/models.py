from django.conf import settings
from django.db import models
from apps.core.models import TimestampedModel

class Department(TimestampedModel):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Employee(TimestampedModel):
    ROLE_CHOICES = [
        ("SALES", "Sales"),
        ("MANAGER", "Manager"),
        ("ADMIN", "Admin"),
    ]
    STATUS_CHOICES = [("ACTIVE", "Active"), ("INACTIVE", "Inactive")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="employee_profile")
    employee_id = models.CharField(max_length=40, unique=True)
    full_name = models.CharField(max_length=150)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="employees")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    joining_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="ACTIVE")
    manager = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="direct_reports")

    def __str__(self):
        return f"{self.full_name} ({self.employee_id})"
