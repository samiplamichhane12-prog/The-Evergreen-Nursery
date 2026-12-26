from rest_framework.routers import DefaultRouter

from .views import AdditionalLabourViewSet, EmployeeViewSet, WagePaymentViewSet

router = DefaultRouter()
router.register("employees", EmployeeViewSet)
router.register("wage-payments", WagePaymentViewSet)
router.register("additional-labour", AdditionalLabourViewSet)
urlpatterns = router.urls
