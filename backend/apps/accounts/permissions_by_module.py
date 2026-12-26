from rest_framework.permissions import BasePermission

from .permissions import ACTION_MAP


def module_permission(module):
    class Permission(BasePermission):
        def has_permission(self, inner_request, view):
            if not inner_request.user or not inner_request.user.is_authenticated:
                return False
            if not getattr(inner_request.user, "is_active", False):
                return False
            if inner_request.user.is_superuser:
                return True
            profile = getattr(inner_request.user, "erp_profile", None)
            if not profile or not profile.is_active or not profile.role or not profile.role.is_active:
                return False
            permissions = profile.role.permissions or {}
            module_permissions = permissions.get(module, [])
            action = ACTION_MAP.get(inner_request.method, "view")
            if isinstance(module_permissions, list):
                return action in module_permissions or "*" in module_permissions
            if isinstance(module_permissions, dict):
                return module_permissions.get(action, False)
            return False
    return Permission
