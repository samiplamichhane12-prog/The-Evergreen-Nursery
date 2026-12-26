from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.test import TestCase

from apps.accounting.models import Account, JournalLine
from apps.finance.models import Expense
from apps.finance.services import post_expense
from apps.inventory.models import Category, LossReason, Product, ProductVariant, StockLoss
from apps.inventory.operations import post_stock_loss
from apps.purchases.models import Purchase, PurchaseLine, Supplier
from apps.purchases.services import post_purchase
from apps.sales.models import Customer, Sale, SaleLine
from apps.sales.services import post_sale, record_customer_receipt
from apps.workforce.models import Employee, WagePayment
from apps.workforce.services import post_wage_payment


class BusinessDayReconciliationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="reconcile", password="test")

    def test_complete_business_day_reconciles(self):
        supplier = Supplier.objects.create(name="Plant Supplier")
        category, _ = Category.objects.get_or_create(name="Plants")
        product = Product.objects.create(name="Rose", sku="WF-ROSE", category=category)
        variant = ProductVariant.objects.create(product=product, sku="WF-ROSE-M", name="Medium")

        purchase = Purchase.objects.create(
            number="WF-PO-1", supplier=supplier, date=date(2026, 1, 1),
            transportation=Decimal("20"), amount_paid=Decimal("100"), created_by=self.user,
        )
        PurchaseLine.objects.create(purchase=purchase, variant=variant, quantity=Decimal("2"), unit_cost=Decimal("100"))
        post_purchase(purchase)
        purchase.refresh_from_db()
        batches = list(variant.purchase_batches.all())
        self.assertEqual(purchase.total, Decimal("220.00"))
        self.assertEqual(purchase.remaining_payable, Decimal("120.00"))
        self.assertEqual(sum((batch.landed_unit_cost for batch in batches), Decimal("0")), Decimal("110.0000"))

        customer = Customer.objects.create(name="Walk-in")
        sale = Sale.objects.create(number="WF-SO-1", customer=customer, date=date(2026, 1, 1), bill_discount=Decimal("10"), created_by=self.user)
        SaleLine.objects.create(sale=sale, variant=variant, quantity=Decimal("1"), unit_price=Decimal("150"), discount=Decimal("0"))
        post_sale(sale, [
            {"method": "cash", "amount": "100"},
            {"method": "credit", "amount": "40"},
        ])
        sale.refresh_from_db()
        self.assertEqual(sale.net_amount, Decimal("140.00"))
        self.assertEqual(sale.cogs, Decimal("110.00"))
        self.assertEqual(sale.gross_profit, Decimal("30.00"))
        record_customer_receipt(sale, date=date(2026, 1, 1), amount=Decimal("40"), method="cash", user=self.user)

        reason, _ = LossReason.objects.get_or_create(name="Dead plants")
        loss = StockLoss.objects.create(
            reference="WF-LOSS-1", variant=variant, reason=reason, date=date(2026, 1, 1),
            quantity=Decimal("1"), cost=Decimal("110"), created_by=self.user,
        )
        post_stock_loss(loss)

        rent = Account.objects.get_or_create(code="6300", defaults={"name": "Rent", "account_type": "expense"})[0]
        expense = Expense.objects.create(
            number="WF-EXP-1", date=date(2026, 1, 1), payee="Vendor", description="Operating expense",
            amount=Decimal("50"), account=rent, created_by=self.user,
        )
        post_expense(expense)

        employee = Employee.objects.create(name="Worker", employee_number="WF-E1")
        wages = WagePayment.objects.create(
            employee=employee, period_start=date(2026, 1, 1), period_end=date(2026, 1, 1),
            gross_amount=Decimal("40"), deductions=Decimal("0"), net_amount=Decimal("40"),
            created_by=self.user,
        )
        post_wage_payment(wages)

        totals = JournalLine.objects.filter(entry__status="posted").aggregate(
            debit=Sum("debit"), credit=Sum("credit"),
        )
        self.assertEqual(totals["debit"], totals["credit"])

        cash = Account.objects.get(code="1000")
        cash_totals = JournalLine.objects.filter(entry__status="posted", account=cash).aggregate(debit=Sum("debit"), credit=Sum("credit"))
        self.assertEqual((cash_totals["debit"] or Decimal("0")) - (cash_totals["credit"] or Decimal("0")), Decimal("0.00"))

        payable = Account.objects.get(code="2000")
        payable_totals = JournalLine.objects.filter(entry__status="posted", account=payable).aggregate(debit=Sum("debit"), credit=Sum("credit"))
        self.assertEqual((payable_totals["credit"] or Decimal("0")) - (payable_totals["debit"] or Decimal("0")), Decimal("170.00"))

        receivable = Account.objects.get(code="1200")
        receivable_totals = JournalLine.objects.filter(entry__status="posted", account=receivable).aggregate(debit=Sum("debit"), credit=Sum("credit"))
        self.assertEqual((receivable_totals["debit"] or Decimal("0")) - (receivable_totals["credit"] or Decimal("0")), Decimal("0.00"))

        variant.stock.refresh_from_db()
        self.assertEqual(variant.stock.quantity, Decimal("0.000"))
