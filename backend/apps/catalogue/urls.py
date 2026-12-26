from rest_framework.routers import DefaultRouter

from .views import AttributeDefinitionViewSet, AttributeOptionViewSet, CategoryAttributeViewSet

router = DefaultRouter()
router.register("attributes", AttributeDefinitionViewSet)
router.register("options", AttributeOptionViewSet)
router.register("category-attributes", CategoryAttributeViewSet)

urlpatterns = router.urls
