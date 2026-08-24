from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from apps.accounts.models import Department, Employee

class DashboardAuthTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        user = User.objects.create_user("sales@test.local", password="testpass")
        dept = Department.objects.create(name="Sales Test")
        Employee.objects.create(
            user=user, employee_id="TEST-001", full_name="Test Sales",
            department=dept, role="SALES", status="ACTIVE",
        )
        self.client.force_authenticate(user=user)

    def test_dashboard_access(self):
        response = self.client.get("/api/dashboard/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("active_customers", response.data)
