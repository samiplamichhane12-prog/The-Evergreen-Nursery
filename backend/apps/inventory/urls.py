from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter
from apps.accounts.permissions_by_module import module_permission

from .opening_stock import OpeningStockSerializer
from .models import CustomerReturn, LossReason, OpeningStock, StockLoss, SupplierReturn
from .operations import inspect_customer_return, post_stock_loss, post_supplier_return
from .stock_operations import CustomerReturnSerializer, LossReasonSerializer, StockLossSerializer, SupplierReturnSerializer
from .services import post_opening_stock
from .views import CategoryViewSet, ProductViewSet, StockMovementViewSet


class OpeningStockViewSet(viewsets.ModelViewSet):
    queryset = OpeningStock.objects.prefetch_related("lines").all()
    serializer_class = OpeningStockSerializer
    permission_classes = [module_permission("inventory")]

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        opening = self.get_object()
        post_opening_stock(opening)
        return Response(OpeningStockSerializer(opening, context={"request": request}).data)


class LossReasonViewSet(viewsets.ModelViewSet):
    queryset = LossReason.objects.all()
    serializer_class = LossReasonSerializer
    permission_classes = [module_permission("inventory")]


class StockLossViewSet(viewsets.ModelViewSet):
    queryset = StockLoss.objects.all()
    serializer_class = StockLossSerializer
    permission_classes = [module_permission("inventory")]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        post_stock_loss(self.get_object())
        return Response(StockLossSerializer(self.get_object()).data)


class CustomerReturnViewSet(viewsets.ModelViewSet):
    queryset = CustomerReturn.objects.all()
    serializer_class = CustomerReturnSerializer
    permission_classes = [module_permission("inventory")]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def inspect(self, request, pk=None):
        inspect_customer_return(self.get_object(), request.data.get("accepted") is True)
        return Response(CustomerReturnSerializer(self.get_object()).data)


class SupplierReturnViewSet(viewsets.ModelViewSet):
    queryset = SupplierReturn.objects.all()
    serializer_class = SupplierReturnSerializer
    permission_classes = [module_permission("inventory")]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        post_supplier_return(self.get_object())
        return Response(SupplierReturnSerializer(self.get_object()).data)

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("products", ProductViewSet)
router.register("stock-movements", StockMovementViewSet)
router.register("opening-stock", OpeningStockViewSet)
router.register("loss-reasons", LossReasonViewSet)
router.register("stock-losses", StockLossViewSet)
router.register("customer-returns", CustomerReturnViewSet)
router.register("supplier-returns", SupplierReturnViewSet)

urlpatterns = router.urls
