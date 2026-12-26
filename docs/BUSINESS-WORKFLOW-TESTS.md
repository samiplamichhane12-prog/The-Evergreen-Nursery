# Business Workflow and Accounting Reconciliation Tests

## Source audit result

Already present:

- Purchase draft/posting, supplier/payment models and FIFO batch creation.
- Sale draft/posting, FIFO allocation, stock movements and basic revenue/COGS journals.
- Stock-loss, customer-return, supplier-return and opening-stock operations.
- Expense and wage posting with accounting entries.
- Balanced journal entry creation/reversal and accounting report endpoints.

Implemented or completed in this pass:

- Purchase bill recognition separate from initial supplier payment.
- Purchase and supplier-payment accounting with Accounts Payable and cash/bank/digital
  payment accounts.
- Sale customer receivable balances and a separate customer receipt/reconciliation
  service and API action.
- Loss operations now consume purchase batches as well as stock, preserving FIFO batch
  quantities.
- Duplicate purchase and sale posting rejection tests.
- A realistic business-day reconciliation test covering purchase, attributable
  transportation, partial supplier payment, sale discount, partial customer
  payment/receipt, loss, operating expense, wages, trial-balance balance, cash,
  payable, receivable and inventory reconciliation.

## Tests

Available isolated SQLite/Django test suite: 32 tests passed.

The business-day reconciliation test passed under SQLite and asserts exact known
balances for a known scenario. It is not evidence of PostgreSQL behavior.

PostgreSQL concurrency/row-lock tests remain unverified. The same stock/FIFO
services use `select_for_update` in portions of their transactions, but this does
not prove PostgreSQL lock behavior or application concurrency in an unavailable
database runtime.

## Reconciliation scenario

The test scenario uses:

- Two units purchased at NPR 100 each plus NPR 20 transportation:
  purchase total NPR 220, landed unit cost NPR 110.
- Initial supplier payment NPR 100; remaining payable NPR 120.
- One unit sold for gross NPR 150, bill discount NPR 10, net NPR 140.
- Cash/payment allocation NPR 100 and credit allocation NPR 40.
- COGS NPR 110 and gross profit NPR 30.
- Customer receipt NPR 40 clears the receivable.
- One unit damaged/dead for NPR 110, reducing stock and batch quantity.
- Operating expense NPR 50 and wages NPR 40.

The test verifies:

- Purchase payable NPR 120 plus expense payable NPR 50 (NPR 170 total).
- Cash account NPR 0 in the constructed scenario.
- Customer receivable NPR 0 after receipt.
- Final stock quantity NPR 0 units.
- Total journal debits equal total journal credits.

## Remaining unverified integrations

- PostgreSQL live migrations, locking, deadlocks and two-user overselling tests.
- Supplier payment method completeness against the business UI and every payment
  path.
- Configurable tax-inclusive/exclusive purchase/sale behavior against live Nepal
  configuration.
- Return accounting not comprehensively reconciled in the workflow test.
- Inventory valuation and report date/PDF/CSV parity against live posted ledgers.
- Bank reconciliation matching and statement import.

## Duplicate/concurrency

Duplicate purchase and sale posting tests pass in the available suite. Concurrent
stock operations are not claimed as passing; PostgreSQL is required for credible
row-lock/concurrency verification.
