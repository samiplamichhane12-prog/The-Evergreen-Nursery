from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.accounts.permissions_by_module import module_permission

from apps.accounting.models import JournalLine
from apps.inventory.models import PurchaseBatch, StockRecord
from apps.purchases.models import Purchase
from apps.sales.models import Sale


@api_view(["GET"])
@permission_classes([module_permission("reports")])
def dashboard(request):
    today = timezone.localdate()
    month_start = today.replace(day=1)
    today_sales = Sale.objects.filter(status=Sale.Status.POSTED, date=today).aggregate(v=Sum("total"))["v"] or Decimal("0")
    today_purchases = Purchase.objects.filter(status=Purchase.Status.POSTED, date=today).aggregate(v=Sum("total"))["v"] or Decimal("0")
    today_lines = JournalLine.objects.filter(entry__status="posted", entry__date=today, account__code__in=["1000", "1010", "1020"])
    today_inflow = today_lines.aggregate(v=Sum("debit"))["v"] or Decimal("0")
    today_outflow = today_lines.aggregate(v=Sum("credit"))["v"] or Decimal("0")
    monthly_sales = Sale.objects.filter(status=Sale.Status.POSTED, date__gte=month_start).aggregate(v=Sum("total"))["v"] or Decimal("0")
    expenses = JournalLine.objects.filter(entry__status="posted", entry__date__gte=month_start, account__account_type="expense").aggregate(v=Sum("debit"))["v"] or Decimal("0")
    gross_profit = Sale.objects.filter(status=Sale.Status.POSTED).aggregate(v=Sum("gross_profit"))["v"] or Decimal("0")
    inventory_value = sum((b.quantity_remaining * b.landed_unit_cost for b in PurchaseBatch.objects.filter(quantity_remaining__gt=0)), Decimal("0"))
    stock_quantity = StockRecord.objects.aggregate(v=Sum("quantity"))["v"] or Decimal("0")
    payable = sum((p.remaining_payable for p in Purchase.objects.filter(status=Purchase.Status.POSTED)), Decimal("0"))
    receivable = sum((s.total for s in Sale.objects.filter(status=Sale.Status.POSTED)), Decimal("0"))

    sales_by_month = []
    for offset in range(5, -1, -1):
        start = (today.replace(day=1) - timedelta(days=32 * offset)).replace(day=1)
        next_month = (start.replace(year=start.year + 1, month=1) if start.month == 12 else start.replace(month=start.month + 1))
        sales_by_month.append({
            "month": start.strftime("%Y-%m"),
            "sales": float(Sale.objects.filter(status=Sale.Status.POSTED, date__gte=start, date__lt=next_month).aggregate(v=Sum("total"))["v"] or 0),
        })

    return Response({
        "today_sales": today_sales,
        "today_purchases": today_purchases,
        "today_cash_inflow": today_inflow,
        "today_cash_outflow": today_outflow,
        "monthly_revenue": monthly_sales,
        "monthly_expenses": expenses,
        "gross_profit": gross_profit,
        "net_profit": gross_profit - expenses,
        "inventory_valuation": inventory_value,
        "stock_quantity": stock_quantity,
        "supplier_payable": payable,
        "customer_receivable": receivable,
        "charts": {"monthly_sales": sales_by_month},
    })


@api_view(["GET"])
@permission_classes([module_permission("reports")])
def reports_export(request):
    report = request.query_params.get("report", "sales")
    fmt = request.query_params.get("format", "csv")
    if report == "sales":
        rows = [("number", "date", "total", "status")] + [(s.number, s.date, s.total, s.status) for s in Sale.objects.all()]
    else:
        rows = [("number", "date", "total", "status")] + [(p.number, p.date, p.total, p.status) for p in Purchase.objects.all()]
    if fmt == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{report}.csv"'
        response.write("\n".join(",".join(str(value) for value in row) for row in rows))
        return response
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
    except ImportError:
        return HttpResponse("ReportLab is not installed.", status=503)
    response = HttpResponse(content_type="application/pdf")
    pdf = canvas.Canvas(response, pagesize=A4)
    y = 800
    for row in rows:
        pdf.drawString(40, y, " | ".join(str(value) for value in row))
        y -= 18
    pdf.save()
    return response
