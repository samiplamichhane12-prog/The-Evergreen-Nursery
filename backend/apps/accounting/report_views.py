from decimal import Decimal

from django.db.models import Sum
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.accounts.permissions_by_module import module_permission

from apps.inventory.models import PurchaseBatch
from apps.purchases.models import Purchase
from apps.sales.models import Sale
from .models import Account, JournalLine


def posted_lines():
    return JournalLine.objects.filter(entry__status="posted").select_related("account", "entry")


@api_view(["GET"])
@permission_classes([module_permission("accounting")])
def general_ledger(request):
    account_id = request.query_params.get("account")
    lines = posted_lines()
    if account_id:
        lines = lines.filter(account_id=account_id)
    return Response([{
        "date": line.entry.date,
        "entry": line.entry.number,
        "account": line.account.code,
        "description": line.description,
        "debit": line.debit,
        "credit": line.credit,
    } for line in lines.order_by("entry__date", "entry_id")])


@api_view(["GET"])
@permission_classes([module_permission("accounting")])
def trial_balance(request):
    rows = []
    for account in Account.objects.filter(is_active=True).order_by("code"):
        totals = posted_lines().filter(account=account).aggregate(debit=Sum("debit"), credit=Sum("credit"))
        debit = totals["debit"] or Decimal("0")
        credit = totals["credit"] or Decimal("0")
        if debit or credit:
            rows.append({"code": account.code, "name": account.name, "debit": debit, "credit": credit})
    return Response(rows)


@api_view(["GET"])
@permission_classes([module_permission("accounting")])
def financial_reports(request):
    report = request.query_params.get("report")
    lines = posted_lines()
    if report == "profit_loss":
        return Response({
            "income": [{"code": a.code, "name": a.name, "amount": posted_lines().filter(account=a).aggregate(amount=Sum("credit"))["amount"] or 0} for a in Account.objects.filter(account_type="revenue")],
            "expenses": [{"code": a.code, "name": a.name, "amount": posted_lines().filter(account=a).aggregate(amount=Sum("debit"))["amount"] or 0} for a in Account.objects.filter(account_type="expense")],
        })
    if report == "balance_sheet":
        def balances(account_type):
            return [{"code": a.code, "name": a.name, "amount": (posted_lines().filter(account=a).aggregate(debit=Sum("debit"))["debit"] or 0) - (posted_lines().filter(account=a).aggregate(credit=Sum("credit"))["credit"] or 0)} for a in Account.objects.filter(account_type=account_type)]
        return Response({"assets": balances("asset"), "liabilities": balances("liability"), "equity": balances("equity")})
    if report == "cash_flow":
        cash_accounts = Account.objects.filter(code__in=["1000", "1010", "1020"])
        return Response([{"code": a.code, "name": a.name, "debit": posted_lines().filter(account=a).aggregate(v=Sum("debit"))["v"] or 0, "credit": posted_lines().filter(account=a).aggregate(v=Sum("credit"))["v"] or 0} for a in cash_accounts])
    if report == "receivable":
        return Response([{"id": s.id, "number": s.number, "customer": s.customer_id, "total": s.total, "status": s.status} for s in Sale.objects.filter(status="posted")])
    if report == "payable":
        return Response([{"id": p.id, "number": p.number, "supplier": p.supplier_id, "total": p.total, "remaining": p.remaining_payable, "status": p.status} for p in Purchase.objects.filter(status="posted")])
    if report == "inventory_valuation":
        return Response([{"variant": b.variant_id, "remaining": b.quantity_remaining, "unit_cost": b.landed_unit_cost, "value": b.quantity_remaining * b.landed_unit_cost} for b in PurchaseBatch.objects.filter(quantity_remaining__gt=0).select_related("variant")])
    if report == "journal":
        return Response([{"number": e.number, "date": e.date, "description": e.description, "status": e.status} for e in __import__("apps.accounting.models", fromlist=["JournalEntry"]).JournalEntry.objects.all()])
    if report == "expense":
        return Response([{"code": a.code, "name": a.name, "amount": posted_lines().filter(account=a).aggregate(v=Sum("debit"))["v"] or 0} for a in Account.objects.filter(account_type="expense")])
    return Response({"detail": "Unknown report."})
