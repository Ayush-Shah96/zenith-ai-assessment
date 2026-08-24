from django.db import models
from apps.core.models import TimestampedModel
from apps.accounts.models import Employee
from apps.customers.models import Customer

class SalesActivity(TimestampedModel):
    ACTIVITY_TYPES = [
        ("CALL", "Call"), ("MEETING", "Meeting"), ("EMAIL", "Email"),
        ("FOLLOW_UP", "Follow-up"), ("NOTE", "Note"), ("VISIT", "Customer Visit"),
    ]
    STATUS_CHOICES = [("PLANNED", "Planned"), ("OPEN", "Open"), ("DONE", "Done"), ("CANCELLED", "Cancelled")]
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="activities")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="activities")
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    occurred_at = models.DateTimeField()
    notes = models.TextField(blank=True)
    follow_up_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="OPEN")
