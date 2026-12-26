from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions_by_module import module_permission

from .models import Purchase, Supplier
from .serializers import PurchaseSerializer, PurchasePaymentSerializer, SupplierSerializer
from .services import post_purchase, record_purchase_payment


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [module_permission("purchases")]


class PurchaseViewSet(viewsets.ModelViewSet):
    queryset = Purchase.objects.prefetch_related("lines").all()
    serializer_class = PurchaseSerializer
    permission_classes = [module_permission("purchases")]

    def destroy(self, request, *args, **kwargs):
        purchase = self.get_object()
        if purchase.status != Purchase.Status.DRAFT:
            return Response({"detail": "Posted purchases cannot be deleted."}, status=400)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        purchase = self.get_object()
        post_purchase(purchase)
        return Response(PurchaseSerializer(purchase, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def payment(self, request, pk=None):
        purchase = self.get_object()
        record_purchase_payment(
            purchase,
            date=request.data["date"],
            amount=request.data["amount"],
            reference=request.data.get("reference", ""),
            notes=request.data.get("notes", ""),
            method=request.data.get("method", "cash"),
            user=request.user,
        )
        return Response(PurchaseSerializer(purchase, context={"request": request}).data)
