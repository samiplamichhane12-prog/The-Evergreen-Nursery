from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import AccountViewSet, BankStatementLineViewSet, JournalEntryViewSet, TaxConfigurationViewSet
from .report_views import financial_reports, general_ledger, trial_balance

router = DefaultRouter()
router.register("accounts", AccountViewSet)
router.register("journal-entries", JournalEntryViewSet)
router.register("bank-statement-lines", BankStatementLineViewSet)
router.register("tax-configurations", TaxConfigurationViewSet)

urlpatterns = router.urls
urlpatterns += [
    path("reports/general-ledger/", general_ledger),
    path("reports/trial-balance/", trial_balance),
    path("reports/", financial_reports),
]
