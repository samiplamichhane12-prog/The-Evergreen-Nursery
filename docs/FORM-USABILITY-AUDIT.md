# Form Usability Audit

## Forms inspected

- Login: [frontend/src/App.tsx](/Users/samip/Documents/TEN/frontend/src/App.tsx)
- Product/category/attribute/product-variant form:
  [frontend/src/pages/CatalogueScreen.tsx](/Users/samip/Documents/TEN/frontend/src/pages/CatalogueScreen.tsx)
- Supplier and purchase bill:
  [frontend/src/pages/PurchasingScreen.tsx](/Users/samip/Documents/TEN/frontend/src/pages/PurchasingScreen.tsx)
- POS/sales cart:
  [frontend/src/pages/PosScreen.tsx](/Users/samip/Documents/TEN/frontend/src/pages/PosScreen.tsx)
- Opening stock:
  [frontend/src/pages/WarehouseScreen.tsx](/Users/samip/Documents/TEN/frontend/src/pages/WarehouseScreen.tsx)
- Losses and returns:
  [frontend/src/pages/LossesReturnsScreen.tsx](/Users/samip/Documents/TEN/frontend/src/pages/LossesReturnsScreen.tsx)
- Expenses and employee:
  [frontend/src/pages/ExpensesWorkforceScreen.tsx](/Users/samip/Documents/TEN/frontend/src/pages/ExpensesWorkforceScreen.tsx)
- User management:
  [frontend/src/pages/UserManagementScreen.tsx](/Users/samip/Documents/TEN/frontend/src/pages/UserManagementScreen.tsx)
- Shared field controls:
  [frontend/src/components/Field.tsx](/Users/samip/Documents/TEN/frontend/src/components/Field.tsx)

## Labels/descriptions corrected

- Supplier name/contact/phone/email/address/notes.
- Purchase bill number/date/supplier/variant/quantity/purchase rate/additional
  expenses/labour/transport/discount/payment.
- POS customer name/phone/address/notes, bill discount, payment method and customer
  payment.
- Product and variant identity, category, description, image, size, variety and
  gradient stops.
- Opening stock date/reference/variant/quantity/unit cost.
- Loss reference/variant/reason/quantity/cost.
- Expense reference/category/account/amount.
- Employee name/number/wage type.
- User username/password/role.

The shared `Field` component provides associated labels, optional helper descriptions,
required indicators and field errors.

## Validation/remaining

Visible labels and descriptions were added to the major forms inspected. Inline,
field-specific validation remains incomplete in several screens; many forms still
depend on native browser validation or API toasts rather than field-adjacent messages.

Fields/forms not fully audited or needing further clarification:

- Accounting journal-entry UI is report-oriented and has no complete entry form in
  the frontend.
- Reports date/filter controls need labelled, field-adjacent descriptions.
- Sync Center is a status table, not a transaction entry form.
- Customer and supplier return subforms contain some remaining unlabeled selects/inputs.
- Catalogue attribute builder and category/attribute fields need a separate pass for
  every option and custom-input control.
- Device registration UI is not implemented in the frontend.

This document does not claim every form complete.
