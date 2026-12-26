from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions_by_module import module_permission
from django.http import HttpResponse

from .models import Customer, Sale
from .serializers import CustomerSerializer, SaleSerializer
from .services import post_sale, record_customer_receipt


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [module_permission("sales")]


class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.prefetch_related("lines").all()
    serializer_class = SaleSerializer
    permission_classes = [module_permission("sales")]

    def destroy(self, request, *args, **kwargs):
        sale = self.get_object()
        if sale.status != Sale.Status.DRAFT:
            return Response({"detail": "Posted sales cannot be deleted."}, status=400)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def receipt(self, request, pk=None):
        sale = self.get_object()
        record_customer_receipt(
            sale,
            date=request.data["date"],
            amount=request.data["amount"],
            method=request.data.get("method", "cash"),
            reference=request.data.get("reference", ""),
            user=request.user,
        )
        return Response(SaleSerializer(sale, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        sale = self.get_object()
        post_sale(sale, request.data.get("payments"))
        return Response(SaleSerializer(sale, context={"request": request}).data)

    @action(detail=True, methods=["get"])
    def pdf(self, request, pk=None):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
        except ImportError:
            return HttpResponse("ReportLab is not installed.", status=503)
        sale = self.get_object()
        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = f'inline; filename="{sale.number}.pdf"'
        pdf = canvas.Canvas(response, pagesize=A4)
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(40, 800, "The Evergreen Nursery")
        pdf.setFont("Helvetica", 11)
        pdf.drawString(40, 775, f"Invoice / receipt: {sale.number}")
        pdf.drawString(40, 758, f"Date: {sale.date}")
        y = 730
        for line in sale.lines.select_related("variant"):
            pdf.drawString(40, y, f"{line.variant.name} ({line.variant.sku}) x {line.quantity}")
            pdf.drawRightString(550, y, str(line.quantity * line.unit_price))
            y -= 18
        pdf.drawString(40, y - 20, f"Gross: {sale.gross_amount}")
        pdf.drawString(40, y - 38, f"Discount: {sale.discount_amount}")
        pdf.drawString(40, y - 56, f"Net: {sale.net_amount}")
        pdf.drawString(40, y - 74, f"Tax: {sale.tax}")
        pdf.drawString(40, y - 92, f"Total: NPR {sale.total}")
        pdf.save()
        return response
