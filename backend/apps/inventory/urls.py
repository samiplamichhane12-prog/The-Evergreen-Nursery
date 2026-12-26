from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter

from .opening_stock import OpeningStockSerializer
from .models import OpeningStock
from .services import post_opening_stock
from .views import CategoryViewSet, ProductViewSet, StockMovementViewSet


class OpeningStockViewSet(viewsets.ModelViewSet):
    queryset = OpeningStock.objects.prefetch_related("lines").all()
    serializer_class = OpeningStockSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        opening = self.get_object()
        post_opening_stock(opening)
        return Response(OpeningStockSerializer(opening, context={"request": request}).data)

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("products", ProductViewSet)
router.register("stock-movements", StockMovementViewSet)
router.register("opening-stock", OpeningStockViewSet)

urlpatterns = router.urls
