from rest_framework.routers import DefaultRouter

from .views import CashBankAccountViewSet, ExpenseCategoryViewSet, ExpenseViewSet

router = DefaultRouter()
router.register("categories", ExpenseCategoryViewSet)
router.register("cash-bank", CashBankAccountViewSet)
router.register("expenses", ExpenseViewSet)
urlpatterns = router.urls
