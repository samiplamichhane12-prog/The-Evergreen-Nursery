from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import BusinessSettings, Role
from .serializers import BusinessSettingsSerializer, RoleSerializer, UserManagementSerializer
from .models import User


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
@ensure_csrf_cookie
def session(request):
    if not request.user.is_authenticated:
        return Response({"authenticated": False})
    profile = getattr(request.user, "erp_profile", None)
    return Response({
        "authenticated": True,
        "id": request.user.id,
        "username": request.user.username,
        "name": request.user.get_full_name() or request.user.username,
        "is_staff": request.user.is_staff,
        "is_superuser": request.user.is_superuser,
        "role": profile.role.name if profile and profile.role else None,
        "permissions": profile.role.permissions if profile and profile.role else {},
    })


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login_view(request):
    user = authenticate(
        request,
        username=request.data.get("username"),
        password=request.data.get("password"),
    )
    if user is None or not user.is_active:
        return Response({"detail": "Invalid username or password."}, status=status.HTTP_400_BAD_REQUEST)
    login(request, user)
    profile = getattr(user, "erp_profile", None)
    return Response({
        "authenticated": True,
        "id": user.id,
        "username": user.username,
        "name": user.get_full_name() or user.username,
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser,
        "role": profile.role.name if profile and profile.role else None,
        "permissions": profile.role.permissions if profile and profile.role else {},
    })


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    logout(request)
    return Response({"authenticated": False})


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAdminUser]


class BusinessSettingsViewSet(viewsets.ModelViewSet):
    queryset = BusinessSettings.objects.all()
    serializer_class = BusinessSettingsSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [permissions.IsAuthenticated()]
        return [permissions.IsAdminUser()]


class UserManagementViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserManagementSerializer
    permission_classes = [permissions.IsAdminUser]
