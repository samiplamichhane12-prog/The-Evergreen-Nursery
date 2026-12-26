from django.urls import path

from .views import dashboard, reports_export

urlpatterns = [
    path("dashboard/", dashboard),
    path("export/", reports_export),
]
