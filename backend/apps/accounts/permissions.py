from rest_framework.permissions import BasePermission


ACTION_MAP = {
    "GET": "view",
    "POST": "add",
    "PUT": "change",
    "PATCH": "change",
    "DELETE": "delete",
}


class ModulePermission(BasePermission):
    module = "general"

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if not getattr(request.user, "is_active", False):
            return False
        if request.user.is_superuser:
            return True
        profile = getattr(request.user, "erp_profile", None)
        if not profile or not profile.is_active or not profile.role or not profile.role.is_active:
            return False
        permissions = profile.role.permissions or {}
        module_permissions = permissions.get(self.module, permissions)
        action = ACTION_MAP.get(request.method, "view")
        if isinstance(module_permissions, list):
            return action in module_permissions or "*" in module_permissions
        if isinstance(module_permissions, dict):
            return module_permissions.get(action, False)
        return False
