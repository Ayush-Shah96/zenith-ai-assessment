from rest_framework.permissions import BasePermission

class RolePermission(BasePermission):
    allowed_roles = set()

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        employee = getattr(request.user, "employee_profile", None)
        return bool(employee and employee.role in self.allowed_roles)

class IsAdmin(RolePermission):
    allowed_roles = {"ADMIN"}

class IsManagerOrAdmin(RolePermission):
    allowed_roles = {"MANAGER", "ADMIN"}

class IsSalesStaff(RolePermission):
    allowed_roles = {"SALES", "MANAGER", "ADMIN"}
