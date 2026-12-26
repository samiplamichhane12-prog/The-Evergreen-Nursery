from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Purchase, Supplier
from .serializers import PurchaseSerializer, PurchasePaymentSerializer, SupplierSerializer
from .services import post_purchase, record_purchase_payment


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [permissions.IsAuthenticated]


class PurchaseViewSet(viewsets.ModelViewSet):
    queryset = Purchase.objects.prefetch_related("lines").all()
    serializer_class = PurchaseSerializer
    permission_classes = [permissions.IsAuthenticated]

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
            user=request.user,
        )
        return Response(PurchaseSerializer(purchase, context={"request": request}).data)
