from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import BusinessSettingsViewSet, RoleViewSet, UserManagementViewSet, login_view, logout_view, session

router = DefaultRouter()
router.register("roles", RoleViewSet)
router.register("settings", BusinessSettingsViewSet)
router.register("users", UserManagementViewSet)

urlpatterns = [
    path("session/", session),
    path("login/", login_view),
    path("logout/", logout_view),
] + router.urls
