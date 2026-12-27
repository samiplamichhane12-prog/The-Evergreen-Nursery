import { useEffect, useState } from "react";
import { api, getCollection } from "../api";
import { toast } from "../components/Toast";
import { Field, controlClass } from "../components/Field";

export default function LossesReturnsScreen() {
  const [reasons, setReasons] = useState<any[]>([]);
  const [losses, setLosses] = useState<any[]>([]);
  const [customerReturns, setCustomerReturns] = useState<any[]>([]);
  const [supplierReturns, setSupplierReturns] = useState<any[]>([]);
  const [variants, setVariants] = useState<any[]>([]);
  const [reasonName, setReasonName] = useState("");
  const [customers, setCustomers] = useState<any[]>([]);
  const [suppliers, setSuppliers] = useState<any[]>([]);

  async function load() {
    setReasons(await getCollection<any>("/loss-reasons/"));
    setLosses(await getCollection<any>("/stock-losses/"));
    setCustomerReturns(await getCollection<any>("/customer-returns/"));
    setSupplierReturns(await getCollection<any>("/supplier-returns/"));
    const products = await getCollection<any>("/products/");
    setVariants(products.flatMap((product: any) => product.variants));
    setCustomers(await getCollection<any>("/sales/customers/"));
    setSuppliers(await getCollection<any>("/purchases/suppliers/"));
  }
  useEffect(() => { load().catch(() => toast.error("Unable to load loss and return data.")); }, []);

  async function addReason() {
    if (!reasonName.trim()) return;
    await api.post("/loss-reasons/", { name: reasonName.trim(), is_active: true });
    setReasonName(""); await load();
  }

  return <div className="space-y-6">
    <div><h1 className="text-2xl font-semibold">Stock Loss & Returns</h1><p className="text-sm text-slate-500">Losses, customer returns and supplier returns</p></div>
    <section className="rounded-lg border bg-white p-4">
      <h2 className="font-medium">Loss reasons</h2>
      <div className="mt-3 flex gap-2"><input value={reasonName} onChange={(event) => setReasonName(event.target.value)} placeholder="Custom reason" className="flex-1 rounded border px-3 py-2" /><button onClick={addReason} className="rounded border px-3">Add</button></div>
      <div className="mt-3 flex flex-wrap gap-2">{reasons.map((reason) => <span key={reason.id} className="rounded bg-slate-100 px-2 py-1 text-xs">{reason.name}</span>)}</div>
    </section>
    <SimpleLossForm reasons={reasons} variants={variants} onSaved={load} />
    <ReturnForms variants={variants} customers={customers} suppliers={suppliers} onSaved={load} />
    <section className="grid gap-4 lg:grid-cols-3">
      <List title="Posted losses" rows={losses.map((row) => `${row.reference} · ${row.quantity} · ${row.status}`)} />
      <List title="Customer returns" rows={customerReturns.map((row) => `${row.reference} · ${row.quantity} · ${row.inspection_status}`)} />
      <List title="Supplier returns" rows={supplierReturns.map((row) => `${row.reference} · ${row.quantity} · ${row.status}`)} />
    </section>
  </div>;
}

function SimpleLossForm({ reasons, variants, onSaved }: { reasons: any[]; variants: any[]; onSaved: () => Promise<void> }) {
  const [reference, setReference] = useState("");
  const [variant, setVariant] = useState("");
  const [reason, setReason] = useState("");
  const [quantity, setQuantity] = useState("1");
  const [cost, setCost] = useState("0");
  async function save() {
    const created = await api.post("/stock-losses/", { reference, variant: Number(variant), reason: Number(reason), custom_reason: "", date: new Date().toISOString().slice(0, 10), quantity, cost, notes: "" });
    await api.post(`/stock-losses/${created.data.id}/post/`);
    await onSaved(); toast.success("Stock loss posted.");
  }
  return <section className="rounded-lg border bg-white p-4"><h2 className="font-medium">Record stock loss</h2><div className="mt-3 grid gap-2 md:grid-cols-5">
    <Field id="loss-reference" label="Loss Reference" required><input id="loss-reference" value={reference} onChange={(event) => setReference(event.target.value)} placeholder="Example: LOSS-2026-001" className={controlClass} /></Field>
    <Field id="loss-variant" label="Product Variant" required><select id="loss-variant" value={variant} onChange={(event) => setVariant(event.target.value)} className={controlClass}><option value="">Select variant</option>{variants.map((item) => <option key={item.id} value={item.id}>{item.sku}</option>)}</select></Field>
    <Field id="loss-reason" label="Loss Reason" required><select id="loss-reason" value={reason} onChange={(event) => setReason(event.target.value)} className={controlClass}><option value="">Select reason</option>{reasons.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></Field>
    <Field id="loss-quantity" label="Stock Loss Quantity" required description="Number of units removed because of damage, death or another recorded loss."><input id="loss-quantity" type="number" min="0.001" value={quantity} onChange={(event) => setQuantity(event.target.value)} className={controlClass} /></Field>
    <Field id="loss-cost" label="Loss Cost (NPR)" required description="Recorded cost of the removed stock."><input id="loss-cost" type="number" min="0" value={cost} onChange={(event) => setCost(event.target.value)} className={controlClass} /></Field>
  </div><button onClick={save} className="mt-3 rounded bg-evergreen-800 px-4 py-2 text-white">Post loss</button></section>;
}

function List({ title, rows }: { title: string; rows: string[] }) {
  return <section className="rounded-lg border bg-white p-4"><h2 className="font-medium">{title}</h2><div className="mt-3 divide-y">{rows.map((row, index) => <div className="py-2 text-sm" key={index}>{row}</div>)}</div></section>;
}

function ReturnForms({ variants, customers, suppliers, onSaved }: { variants: any[]; customers: any[]; suppliers: any[]; onSaved: () => Promise<void> }) {
  const [customer, setCustomer] = useState("");
  const [supplier, setSupplier] = useState("");
  const [variant, setVariant] = useState("");
  const [quantity, setQuantity] = useState("1");
  async function customerReturn() {
    const created = await api.post("/customer-returns/", { reference: `CR-${Date.now()}`, customer: customer ? Number(customer) : null, variant: Number(variant), date: new Date().toISOString().slice(0, 10), quantity, reason: "" });
    await api.post(`/customer-returns/${created.data.id}/inspect/`, { accepted: true });
    await onSaved(); toast.success("Customer return inspected and posted.");
  }
  async function supplierReturn() {
    const created = await api.post("/supplier-returns/", { reference: `SR-${Date.now()}`, supplier: Number(supplier), variant: Number(variant), date: new Date().toISOString().slice(0, 10), quantity, reason: "" });
    await api.post(`/supplier-returns/${created.data.id}/post/`);
    await onSaved(); toast.success("Supplier return posted.");
  }
  return <section className="grid gap-4 rounded-lg border bg-white p-4 lg:grid-cols-2">
    <div><h2 className="font-medium">Customer return</h2><div className="mt-3 grid gap-2"><select value={customer} onChange={(event) => setCustomer(event.target.value)} className="rounded border px-3 py-2"><option value="">Optional customer</option>{customers.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select><VariantAndQuantity variant={variant} setVariant={setVariant} quantity={quantity} setQuantity={setQuantity} variants={variants} /><button onClick={customerReturn} className="rounded border px-3 py-2">Inspect & accept</button></div></div>
    <div><h2 className="font-medium">Supplier return</h2><div className="mt-3 grid gap-2"><select value={supplier} onChange={(event) => setSupplier(event.target.value)} className="rounded border px-3 py-2"><option value="">Supplier</option>{suppliers.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select><VariantAndQuantity variant={variant} setVariant={setVariant} quantity={quantity} setQuantity={setQuantity} variants={variants} /><button onClick={supplierReturn} className="rounded border px-3 py-2">Post supplier return</button></div></div>
  </section>;
}

function VariantAndQuantity({ variant, setVariant, quantity, setQuantity, variants }: { variant: string; setVariant: (value: string) => void; quantity: string; setQuantity: (value: string) => void; variants: any[] }) {
  return <><select value={variant} onChange={(event) => setVariant(event.target.value)} className="rounded border px-3 py-2"><option value="">Variant</option>{variants.map((item) => <option key={item.id} value={item.id}>{item.sku}</option>)}</select><input value={quantity} onChange={(event) => setQuantity(event.target.value)} className="rounded border px-3 py-2" /></>;
}
