from rest_framework.routers import DefaultRouter

from .views import AuditEventViewSet

router = DefaultRouter()
router.register("events", AuditEventViewSet)
urlpatterns = router.urls
