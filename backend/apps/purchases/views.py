from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Purchase, Supplier
from .serializers import PurchaseSerializer, SupplierSerializer
from .services import post_purchase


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
