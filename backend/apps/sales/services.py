from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.accounting.models import Account
from apps.accounting.services import create_posted_entry
from apps.inventory.models import PurchaseBatch, StockMovement, StockRecord
from .models import FIFOAllocation, Sale, SalePayment


def _account(code, name, account_type):
    account, _ = Account.objects.get_or_create(code=code, defaults={"name": name, "account_type": account_type})
    return account


@transaction.atomic
def post_sale(sale, payments=None):
    if sale.status != Sale.Status.DRAFT:
        raise ValidationError({"detail": "Only draft sales can be posted."})

    sale = Sale.objects.select_for_update().get(pk=sale.pk)
    lines = list(sale.lines.select_related("variant").select_for_update())
    if not lines:
        raise ValidationError({"lines": "At least one sale line is required."})

    gross = sum((line.quantity * line.unit_price for line in lines), Decimal("0"))
    item_discount = sum((line.discount for line in lines), Decimal("0"))
    bill_discount = sale.bill_discount
    discount = item_discount + bill_discount
    net = gross - discount
    tax = sum((line.tax for line in lines), Decimal("0"))
    total = net + tax
    if net < 0 or total < 0:
        raise ValidationError({"detail": "Sale discounts cannot exceed the gross amount."})

    cogs = Decimal("0")
    for line in lines:
        remaining = line.quantity
        stock = StockRecord.objects.select_for_update().get(variant=line.variant)
        if stock.quantity < remaining:
            raise ValidationError({"lines": f"Insufficient stock for {line.variant.sku}."})

        batches = list(
            PurchaseBatch.objects.select_for_update()
            .filter(variant=line.variant, quantity_remaining__gt=0)
            .order_by("purchased_at", "id")
        )
        if sum((batch.quantity_remaining for batch in batches), Decimal("0")) < remaining:
            raise ValidationError({"lines": f"Insufficient purchase-batch quantity for {line.variant.sku}."})

        for batch in batches:
            if remaining <= 0:
                break
            allocated = min(remaining, batch.quantity_remaining)
            batch.quantity_remaining -= allocated
            batch.save(update_fields=["quantity_remaining"])
            cost = batch.landed_unit_cost or batch.unit_cost
            FIFOAllocation.objects.create(sale_line=line, batch=batch, quantity=allocated, unit_cost=cost)
            cogs += allocated * cost
            remaining -= allocated

        stock.quantity -= line.quantity
        stock._allow_stock_update = True
        stock.save(update_fields=["quantity", "updated_at"])
        StockMovement.objects.create(
            variant=line.variant,
            quantity=line.quantity,
            movement_type=StockMovement.MovementType.SALE,
            reference=sale.number,
            occurred_at=timezone.now(),
            user=sale.created_by,
        )

    payment_rows = payments or [{"method": "credit", "amount": str(total)}]
    payment_total = sum((Decimal(str(row["amount"])) for row in payment_rows), Decimal("0"))
    if payment_total != total:
        raise ValidationError({"payments": "Payment and credit allocations must equal the sale total."})
    SalePayment.objects.filter(sale=sale).delete()
    for row in payment_rows:
        SalePayment.objects.create(
            sale=sale,
            method=row["method"],
            amount=Decimal(str(row["amount"])),
            reference=row.get("reference", ""),
            created_by=sale.created_by,
        )

    gross_profit = net - cogs
    profit_margin = (gross_profit / net * Decimal("100")) if net else Decimal("0")
    discount_percentage = (discount / gross * Decimal("100")) if gross else Decimal("0")
    sale.gross_amount = gross.quantize(Decimal("0.01"))
    sale.item_discount = item_discount.quantize(Decimal("0.01"))
    sale.bill_discount = bill_discount.quantize(Decimal("0.01"))
    sale.discount_amount = discount.quantize(Decimal("0.01"))
    sale.discount_percentage = discount_percentage.quantize(Decimal("0.0001"))
    sale.net_amount = net.quantize(Decimal("0.01"))
    sale.cogs = cogs.quantize(Decimal("0.01"))
    sale.gross_profit = gross_profit.quantize(Decimal("0.01"))
    sale.profit_margin = profit_margin.quantize(Decimal("0.0001"))
    sale.subtotal = net.quantize(Decimal("0.01"))
    sale.tax = tax.quantize(Decimal("0.01"))
    sale.total = total.quantize(Decimal("0.01"))
    paid = sum((Decimal(str(row["amount"])) for row in payment_rows if row["method"] != "credit"), Decimal("0"))
    sale.amount_paid = paid.quantize(Decimal("0.01"))
    sale.remaining_receivable = (total - paid).quantize(Decimal("0.01"))
    sale.status = Sale.Status.POSTED
    sale.save(update_fields=[
        "gross_amount", "item_discount", "bill_discount", "discount_amount", "discount_percentage",
        "net_amount", "cogs", "gross_profit", "profit_margin", "subtotal", "tax", "total",
        "amount_paid", "remaining_receivable", "status",
    ])

    cash = _account("1000", "Cash", "asset")
    bank = _account("1010", "Bank", "asset")
    digital = _account("1020", "Digital Payments", "asset")
    receivable = _account("1200", "Accounts Receivable", "asset")
    inventory = _account("1300", "Inventory", "asset")
    revenue = _account("4000", "Sales Revenue", "revenue")
    cogs_account = _account("5000", "Cost of Goods Sold", "expense")
    tax_account = _account("2100", "Sales Tax Payable", "liability")

    revenue_lines = []
    collected = Decimal("0")
    for row in payment_rows:
        amount = Decimal(str(row["amount"]))
        if row["method"] == "credit":
            continue
        collected += amount
        account = {"cash": cash, "bank": bank, "digital": digital}.get(row["method"])
        if account:
            revenue_lines.append({"account": account.id, "debit": amount, "credit": "0"})
    credit_amount = sum((Decimal(str(row["amount"])) for row in payment_rows if row["method"] == "credit"), Decimal("0"))
    if credit_amount:
        revenue_lines.append({"account": receivable.id, "debit": credit_amount, "credit": "0"})
    if tax:
        revenue_lines.append({"account": tax_account.id, "debit": "0", "credit": tax})
    revenue_lines.append({"account": revenue.id, "debit": "0", "credit": net})
    create_posted_entry(
        number=f"{sale.number}-REV",
        date=sale.date,
        description=f"Revenue recognition for {sale.number}",
        lines=revenue_lines,
        user=sale.created_by,
        source_type="Sale",
        source_id=sale.id,
        event_key=f"Sale:{sale.id}:revenue",
    )
    create_posted_entry(
        number=f"{sale.number}-COGS",
        date=sale.date,
        description=f"Cost of goods sold for {sale.number}",
        lines=[
            {"account": cogs_account.id, "debit": cogs, "credit": "0"},
            {"account": inventory.id, "debit": "0", "credit": cogs},
        ],
        user=sale.created_by,
        source_type="Sale",
        source_id=sale.id,
        event_key=f"Sale:{sale.id}:cogs",
    )
    return sale


@transaction.atomic
def record_customer_receipt(sale, *, date, amount, method="cash", reference="", user):
    sale = Sale.objects.select_for_update().get(pk=sale.pk)
    amount = Decimal(str(amount))
    if amount <= 0:
        raise ValidationError({"amount": "Receipt amount must be positive."})
    if sale.status != Sale.Status.POSTED:
        raise ValidationError({"detail": "Receipts require a posted sale."})
    if amount > sale.remaining_receivable:
        raise ValidationError({"amount": "Receipt cannot exceed remaining receivable."})
    SalePayment.objects.create(
        sale=sale,
        method=method,
        amount=amount,
        reference=reference,
        created_by=user,
    )
    sale.amount_paid = (sale.amount_paid + amount).quantize(Decimal("0.01"))
    sale.remaining_receivable = (sale.remaining_receivable - amount).quantize(Decimal("0.01"))
    sale.save(update_fields=["amount_paid", "remaining_receivable"])
    receivable = _account("1200", "Accounts Receivable", "asset")
    cash = _account("1000", "Cash", "asset")
    bank = _account("1010", "Bank", "asset")
    digital = _account("1020", "Digital Payments", "asset")
    collected_account = {"cash": cash, "bank": bank, "digital": digital}.get(method)
    if not collected_account:
        raise ValidationError({"method": "Customer receipts require cash, bank or digital payment."})
    create_posted_entry(
        number=f"{sale.number}-RCPT-{sale.payments.count()}",
        date=date,
        description=f"Customer receipt for {sale.number}",
        lines=[
            {"account": collected_account.id, "debit": amount, "credit": "0"},
            {"account": receivable.id, "debit": "0", "credit": amount},
        ],
        user=user,
        source_type="CustomerReceipt",
        source_id=sale.payments.last().id,
        event_key=f"CustomerReceipt:{sale.payments.last().id}",
    )
    return sale
