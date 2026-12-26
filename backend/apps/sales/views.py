from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Customer, Sale
from .serializers import CustomerSerializer, SaleSerializer
from .services import post_sale


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated]


class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.prefetch_related("lines").all()
    serializer_class = SaleSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        sale = self.get_object()
        post_sale(sale)
        return Response(SaleSerializer(sale, context={"request": request}).data)
