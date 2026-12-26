import { useEffect, useState } from "react";
import type { FormEvent, ReactNode } from "react";
import { api, getCollection } from "../api";
import { toast } from "../components/Toast";

type Supplier = { id: number; name: string; contact_name: string; phone: string; email: string; address: string; notes: string };
type Variant = { id: number; sku: string; name: string };
type Purchase = { id: number; number: string; supplier: number; date: string; total: string; amount_paid: string; remaining_payable: string; status: string };

export default function PurchasingScreen() {
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [purchases, setPurchases] = useState<Purchase[]>([]);
  const [variants, setVariants] = useState<Variant[]>([]);
  const [supplierOpen, setSupplierOpen] = useState(false);
  const [purchaseOpen, setPurchaseOpen] = useState(false);

  async function load() {
    const supplierRows = await getCollection<Supplier>("/purchases/suppliers/");
    const purchaseRows = await getCollection<Purchase>("/purchases/purchases/");
    const products = await getCollection<any>("/products/");
    setSuppliers(supplierRows);
    setPurchases(purchaseRows);
    setVariants(products.flatMap((product) => product.variants));
  }

  useEffect(() => { load().catch(() => toast.error("Unable to load purchasing data.")); }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div><h1 className="text-2xl font-semibold">Purchasing</h1><p className="text-sm text-slate-500">Suppliers and purchase bills</p></div>
        <div className="flex gap-2"><button onClick={() => setSupplierOpen(true)} className="rounded border px-4 py-2">New supplier</button><button onClick={() => setPurchaseOpen(true)} className="rounded bg-evergreen-800 px-4 py-2 text-white">New purchase</button></div>
      </div>
      <section className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-lg border bg-white p-4">
          <h2 className="font-medium">Suppliers</h2>
          <div className="mt-3 divide-y">{suppliers.map((supplier) => <div className="py-3" key={supplier.id}><div className="font-medium">{supplier.name}</div><div className="text-xs text-slate-500">{supplier.contact_name} · {supplier.phone}</div></div>)}</div>
          {suppliers.length === 0 && <p className="py-4 text-sm text-slate-500">No suppliers.</p>}
        </div>
        <div className="overflow-x-auto rounded-lg border bg-white p-4">
          <h2 className="font-medium">Purchase bills</h2>
          <table className="mt-3 w-full text-sm"><thead><tr className="text-left"><th>Bill</th><th>Date</th><th>Total</th><th>Paid</th><th>Payable</th><th>Status</th><th /></tr></thead><tbody>
            {purchases.map((purchase) => <tr key={purchase.id} className="border-t">
              <td className="py-2">{purchase.number}</td><td>{purchase.date}</td><td>{purchase.total}</td><td>{purchase.amount_paid}</td><td>{purchase.remaining_payable}</td><td>{purchase.status}</td>
              <td>{purchase.status === "draft" ? <button onClick={async () => { await api.post(`/purchases/purchases/${purchase.id}/post/`); await load(); }} className="underline">Post</button> : <button onClick={async () => {
                const amount = window.prompt("Payment amount");
                if (amount) { await api.post(`/purchases/purchases/${purchase.id}/payment/`, { date: new Date().toISOString().slice(0, 10), amount }); await load(); }
              }} className="underline">Pay</button>}</td>
            </tr>)}
          </tbody></table>
        </div>
      </section>
      {supplierOpen && <SupplierForm onClose={() => setSupplierOpen(false)} onSaved={load} />}
      {purchaseOpen && <PurchaseForm suppliers={suppliers} variants={variants} onClose={() => setPurchaseOpen(false)} onSaved={load} />}
    </div>
  );
}

function SupplierForm({ onClose, onSaved }: { onClose: () => void; onSaved: () => Promise<void> }) {
  const [name, setName] = useState("");
  const [contactName, setContactName] = useState("");
  const [phone, setPhone] = useState("");
  const [address, setAddress] = useState("");
  const [email, setEmail] = useState("");
  const [notes, setNotes] = useState("");
  async function save(event: FormEvent) {
    event.preventDefault();
    await api.post("/purchases/suppliers/", { name, contact_name: contactName, phone, address, email, notes, is_active: true });
    await onSaved(); toast.success("Supplier created."); onClose();
  }
  return <Modal title="New supplier" onClose={onClose}><form onSubmit={save} className="grid gap-3">
    <input required value={name} onChange={(event) => setName(event.target.value)} placeholder="Name" className="rounded border px-3 py-2" />
    <input value={contactName} onChange={(event) => setContactName(event.target.value)} placeholder="Contact person" className="rounded border px-3 py-2" />
    <input value={phone} onChange={(event) => setPhone(event.target.value)} placeholder="Phone" className="rounded border px-3 py-2" />
    <input value={email} onChange={(event) => setEmail(event.target.value)} placeholder="Email" className="rounded border px-3 py-2" />
    <textarea value={address} onChange={(event) => setAddress(event.target.value)} placeholder="Address" className="rounded border px-3 py-2" />
    <textarea value={notes} onChange={(event) => setNotes(event.target.value)} placeholder="Notes" className="rounded border px-3 py-2" />
    <Actions onClose={onClose} />
  </form></Modal>;
}

function PurchaseForm({ suppliers, variants, onClose, onSaved }: { suppliers: Supplier[]; variants: Variant[]; onClose: () => void; onSaved: () => Promise<void> }) {
  const [number, setNumber] = useState("");
  const [supplier, setSupplier] = useState(String(suppliers[0]?.id || ""));
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10));
  const [variant, setVariant] = useState(String(variants[0]?.id || ""));
  const [quantity, setQuantity] = useState("1");
  const [unitCost, setUnitCost] = useState("0");
  const [expenses, setExpenses] = useState("0");
  const [labour, setLabour] = useState("0");
  const [transport, setTransport] = useState("0");
  const [discount, setDiscount] = useState("0");
  const [paid, setPaid] = useState("0");
  async function save(event: FormEvent) {
    event.preventDefault();
    await api.post("/purchases/purchases/", {
      number, supplier: Number(supplier), date,
      additional_expenses: expenses, allocated_labour: labour, transportation: transport, discount, amount_paid: paid,
      lines: [{ variant: Number(variant), quantity, unit_cost: unitCost, tax: "0" }],
    });
    await onSaved(); toast.success("Purchase bill created."); onClose();
  }
  return <Modal title="New purchase bill" onClose={onClose}><form onSubmit={save} className="grid gap-3 md:grid-cols-2">
    <input required value={number} onChange={(event) => setNumber(event.target.value)} placeholder="Unique bill number" className="rounded border px-3 py-2" />
    <input type="date" value={date} onChange={(event) => setDate(event.target.value)} className="rounded border px-3 py-2" />
    <select value={supplier} onChange={(event) => setSupplier(event.target.value)} className="rounded border px-3 py-2">{suppliers.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select>
    <select value={variant} onChange={(event) => setVariant(event.target.value)} className="rounded border px-3 py-2">{variants.map((item) => <option key={item.id} value={item.id}>{item.name} ({item.sku})</option>)}</select>
    <input value={quantity} onChange={(event) => setQuantity(event.target.value)} placeholder="Quantity" className="rounded border px-3 py-2" />
    <input value={unitCost} onChange={(event) => setUnitCost(event.target.value)} placeholder="Unit cost" className="rounded border px-3 py-2" />
    <input value={expenses} onChange={(event) => setExpenses(event.target.value)} placeholder="Additional expenses" className="rounded border px-3 py-2" />
    <input value={labour} onChange={(event) => setLabour(event.target.value)} placeholder="Allocated labour" className="rounded border px-3 py-2" />
    <input value={transport} onChange={(event) => setTransport(event.target.value)} placeholder="Transportation" className="rounded border px-3 py-2" />
    <input value={discount} onChange={(event) => setDiscount(event.target.value)} placeholder="Discount" className="rounded border px-3 py-2" />
    <input value={paid} onChange={(event) => setPaid(event.target.value)} placeholder="Amount paid" className="rounded border px-3 py-2" />
    <Actions onClose={onClose} />
  </form></Modal>;
}

function Modal({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  return <div className="fixed inset-0 z-50 grid place-items-center bg-slate-900/40 p-4"><div className="max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-lg bg-white p-5"><div className="flex justify-between"><h2 className="text-lg font-semibold">{title}</h2><button onClick={onClose}>Close</button></div><div className="mt-4">{children}</div></div></div>;
}

function Actions({ onClose }: { onClose: () => void }) {
  return <div className="flex justify-end gap-2 md:col-span-2"><button type="button" onClick={onClose} className="rounded border px-4 py-2">Cancel</button><button className="rounded bg-evergreen-800 px-4 py-2 text-white">Save</button></div>;
}
