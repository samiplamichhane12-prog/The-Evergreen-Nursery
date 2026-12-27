import { useEffect, useState } from "react";
import type { ReactNode } from "react";
import { api, getCollection } from "../api";
import { toast } from "../components/Toast";
import { Field, controlClass } from "../components/Field";

export default function ExpensesWorkforceScreen() {
  const [categories, setCategories] = useState<any[]>([]);
  const [expenses, setExpenses] = useState<any[]>([]);
  const [employees, setEmployees] = useState<any[]>([]);
  const [payments, setPayments] = useState<any[]>([]);
  const [accounts, setAccounts] = useState<any[]>([]);

  async function load() {
    setCategories(await getCollection<any>("/finance/categories/"));
    setExpenses(await getCollection<any>("/finance/expenses/"));
    setEmployees(await getCollection<any>("/workforce/employees/"));
    setPayments(await getCollection<any>("/workforce/wage-payments/"));
    setAccounts(await getCollection<any>("/accounting/accounts/"));
  }
  useEffect(() => { load().catch(() => toast.error("Unable to load finance/workforce.")); }, []);

  return <div className="space-y-6">
    <div><h1 className="text-2xl font-semibold">Expenses & Workforce</h1></div>
    <div className="grid gap-4 lg:grid-cols-2">
      <ExpenseForm categories={categories} accounts={accounts} onSaved={load} />
      <EmployeeForm onSaved={load} />
    </div>
    <section className="grid gap-4 lg:grid-cols-2">
      <Section title="Expenses">{expenses.map((expense) => <div key={expense.id} className="border-t py-2 text-sm">{expense.number} · NPR {expense.amount} · {expense.status}</div>)}</Section>
      <Section title="Employees">{employees.map((employee) => <div key={employee.id} className="border-t py-2 text-sm">{employee.name} · {employee.wage_type}</div>)}</Section>
      <Section title="Wage payments">{payments.map((payment) => <div key={payment.id} className="border-t py-2 text-sm">Employee {payment.employee} · NPR {payment.net_amount} · {payment.status}</div>)}</Section>
    </section>
  </div>;
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return <section className="rounded-lg border bg-white p-4"><h2 className="font-medium">{title}</h2>{children}</section>;
}

function ExpenseForm({ categories, accounts, onSaved }: { categories: any[]; accounts: any[]; onSaved: () => Promise<void> }) {
  const [number, setNumber] = useState("");
  const [category, setCategory] = useState("");
  const [amount, setAmount] = useState("0");
  const [account, setAccount] = useState("");
  async function save() {
    const created = await api.post("/finance/expenses/", { number, date: new Date().toISOString().slice(0, 10), payee: "General", description: "Expense", amount, category: category ? Number(category) : null, account: Number(account), purchase: null, cash_bank_account: null });
    await api.post(`/finance/expenses/${created.data.id}/post/`);
    await onSaved(); toast.success("Expense posted.");
  }
  return <section className="rounded-lg border bg-white p-4"><h2 className="font-medium">Post expense</h2><div className="mt-3 space-y-2">
    <Field id="expense-number" label="Expense Reference" required>
      <input id="expense-number" value={number} onChange={(event) => setNumber(event.target.value)} placeholder="Example: EXP-2026-001" className={controlClass} />
    </Field>
    <Field id="expense-category" label="Expense Category" description="Choose the operating cost type. Direct purchase-related costs should be allocated on the purchase bill instead.">
      <select id="expense-category" value={category} onChange={(event) => setCategory(event.target.value)} className={controlClass}><option value="">Select category</option>{categories.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select>
    </Field>
    <Field id="expense-account" label="Expense Account" required>
      <select id="expense-account" value={account} onChange={(event) => setAccount(event.target.value)} className={controlClass}><option value="">Select expense account</option>{accounts.filter((item) => item.account_type === "expense").map((item) => <option key={item.id} value={item.id}>{item.code} · {item.name}</option>)}</select>
    </Field>
    <Field id="expense-amount" label="Expense Amount (NPR)" required>
      <input id="expense-amount" type="number" min="0" value={amount} onChange={(event) => setAmount(event.target.value)} className={controlClass} />
    </Field>
    <button onClick={save} className="rounded bg-evergreen-800 px-4 py-2 text-white">Post expense</button>
  </div></section>;
}

function EmployeeForm({ onSaved }: { onSaved: () => Promise<void> }) {
  const [name, setName] = useState("");
  const [number, setNumber] = useState("");
  const [wageType, setWageType] = useState("monthly");
  async function save() {
    await api.post("/workforce/employees/", { name, employee_number: number, wage_type: wageType, is_active: true });
    await onSaved(); toast.success("Employee created.");
  }
  return <section className="rounded-lg border bg-white p-4"><h2 className="font-medium">New employee</h2><div className="mt-3 space-y-2">
    <Field id="employee-name" label="Employee Name" required>
      <input id="employee-name" value={name} onChange={(event) => setName(event.target.value)} placeholder="Enter employee name" className={controlClass} />
    </Field>
    <Field id="employee-number" label="Employee Number" required>
      <input id="employee-number" value={number} onChange={(event) => setNumber(event.target.value)} placeholder="Example: EMP-001" className={controlClass} />
    </Field>
    <Field id="employee-wage-type" label="Wage Type" description="Choose how this employee is normally paid.">
      <select id="employee-wage-type" value={wageType} onChange={(event) => setWageType(event.target.value)} className={controlClass}><option value="daily">Daily wage — Paid based on days worked.</option><option value="monthly">Monthly salary — Paid on a fixed monthly basis.</option><option value="hourly">Hourly wage — Paid based on hours worked.</option></select>
    </Field>
    <button onClick={save} className="rounded bg-evergreen-800 px-4 py-2 text-white">Create employee</button>
  </div></section>;
}
