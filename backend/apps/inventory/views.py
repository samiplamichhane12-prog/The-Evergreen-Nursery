from rest_framework import permissions, viewsets

from .models import Category, Product, StockMovement
from .serializers import CategorySerializer, ProductSerializer, StockMovementSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category").prefetch_related("variants")
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockMovement.objects.select_related("variant", "user")
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAuthenticated]
