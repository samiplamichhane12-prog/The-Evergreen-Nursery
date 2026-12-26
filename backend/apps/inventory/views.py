from django.db.models import Sum
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions_by_module import module_permission

from apps.purchases.models import PurchaseLine
from apps.sales.models import SaleLine
from .models import Category, Product, StockMovement
from .serializers import CategorySerializer, ProductSerializer, StockMovementSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [module_permission("inventory")]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category").prefetch_related("variants")
    serializer_class = ProductSerializer
    permission_classes = [module_permission("inventory")]

    @action(detail=False, methods=["get"])
    def warehouse(self, request):
        products = self.get_queryset().order_by("name")
        data = []
        for product in products:
            variants = []
            for variant in product.variants.all():
                purchased = PurchaseLine.objects.filter(variant=variant).aggregate(total=Sum("quantity"))["total"]
                sold = SaleLine.objects.filter(variant=variant).aggregate(total=Sum("quantity"))["total"]
                batches = list(variant.purchase_batches.values("quantity_original", "quantity_remaining", "unit_cost", "landed_unit_cost", "supplier_name", "purchase_bill", "purchased_at"))
                movements = list(variant.movements.values("quantity", "movement_type", "reference", "occurred_at", "unit_cost"))
                variants.append({
                    "id": variant.id,
                    "name": variant.name,
                    "sku": variant.sku,
                    "current_stock": getattr(getattr(variant, "stock", None), "quantity", 0),
                    "total_purchased": purchased or 0,
                    "total_sold": sold or 0,
                    "total_returned": 0,
                    "total_damaged": 0,
                    "purchase_history": batches,
                    "sales_history": [m for m in movements if m["movement_type"] == "sale"],
                    "supplier_history": [{"supplier": b["supplier_name"], "bill": b["purchase_bill"], "date": b["purchased_at"]} for b in batches],
                    "cost_history": [{"unit_cost": b["unit_cost"], "landed_unit_cost": b["landed_unit_cost"], "date": b["purchased_at"]} for b in batches],
                })
            data.append({
                "id": product.id,
                "name": product.name,
                "category": product.category.name,
                "current_stock": sum((float(v["current_stock"]) for v in variants), 0),
                "variants": variants,
            })
        return Response(data)


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockMovement.objects.select_related("variant", "user")
    serializer_class = StockMovementSerializer
    permission_classes = [module_permission("inventory")]
