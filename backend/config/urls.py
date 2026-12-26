from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from .health import health

urlpatterns = [
    path("healthz/", health),
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/accounting/", include("apps.accounting.urls")),
    path("api/purchases/", include("apps.purchases.urls")),
    path("api/sales/", include("apps.sales.urls")),
    path("api/catalogue/", include("apps.catalogue.urls")),
    path("api/finance/", include("apps.finance.urls")),
    path("api/workforce/", include("apps.workforce.urls")),
    path("api/reports/", include("apps.reports.urls")),
    path("api/audit/", include("apps.audit.urls")),
    path("api/sync/", include("apps.sync.urls")),
    path("api/", include("apps.inventory.urls")),
]
