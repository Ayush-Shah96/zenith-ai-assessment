from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import ZenithTokenObtainPairSerializer, UserSerializer
from .models import Employee
from apps.core.permissions import IsAdmin, IsManagerOrAdmin

class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = ZenithTokenObtainPairSerializer

class MeView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        return Response(UserSerializer(request.user).data)

class EmployeeListView(APIView):
    permission_classes = [IsManagerOrAdmin]
    def get(self, request):
        return Response(list(
            Employee.objects.select_related("department", "manager")
            .order_by("full_name")
            .values(
                "id", "employee_id", "full_name", "department__name",
                "role", "status", "email", "phone"
            )
        ))
