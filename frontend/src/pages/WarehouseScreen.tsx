import { Fragment, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api, getCollection } from "../api";
import { toast } from "../components/Toast";
import { Field, controlClass } from "../components/Field";

type Variant = { id: number; name: string; sku: string; current_stock: number; total_purchased: number; total_sold: number; total_returned: number; total_damaged: number; purchase_history: any[]; sales_history: any[]; supplier_history: any[]; cost_history: any[] };
type Product = { id: number; name: string; category: string; current_stock: number; variants: Variant[] };

export default function WarehouseScreen() {
  const [products, setProducts] = useState<Product[]>([]);
  const [expanded, setExpanded] = useState<number[]>([]);
  const [openingOpen, setOpeningOpen] = useState(false);

  async function load() {
    setProducts(await getCollection<Product>("/products/warehouse/"));
  }
  useEffect(() => { load().catch(() => toast.error("Unable to load warehouse.")); }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between"><div><h1 className="text-2xl font-semibold">Warehouse</h1><p className="text-sm text-slate-500">Alphabetical stock listing</p></div><button onClick={() => setOpeningOpen(true)} className="rounded bg-evergreen-800 px-4 py-2 text-white">Opening stock</button></div>
      <div className="overflow-x-auto rounded-lg border bg-white">
        <table className="w-full text-sm"><thead className="bg-slate-50 text-left"><tr><th className="px-4 py-3">Product</th><th>Category</th><th>Current stock</th><th /></tr></thead><tbody>
          {products.map((product) => (
            <Fragment key={product.id}>
              <tr className="border-t"><td className="px-4 py-3 font-medium">{product.name}</td><td>{product.category}</td><td>{product.current_stock}</td><td><button onClick={() => setExpanded((ids) => ids.includes(product.id) ? ids.filter((id) => id !== product.id) : [...ids, product.id])}>{expanded.includes(product.id) ? "Collapse" : "Expand"}</button></td></tr>
              {expanded.includes(product.id) && <tr><td colSpan={4} className="bg-slate-50 p-4">
                {product.variants.map((variant) => <div key={variant.id} className="mb-3 rounded border bg-white p-3">
                  <div className="font-medium">{variant.name} · {variant.sku}</div>
                  <div className="mt-2 grid gap-2 text-xs sm:grid-cols-6"><span>Purchased: {variant.total_purchased}</span><span>Sold: {variant.total_sold}</span><span>Returned: {variant.total_returned}</span><span>Damaged: {variant.total_damaged}</span><span>Current: {variant.current_stock}</span></div>
                  <div className="mt-3 grid gap-3 text-xs md:grid-cols-2">
                    <History title="Purchase history" rows={variant.purchase_history} />
                    <History title="Sales history" rows={variant.sales_history} />
                    <History title="Supplier history" rows={variant.supplier_history} />
                    <History title="Cost history" rows={variant.cost_history} />
                  </div>
                </div>)}
              </td></tr>}
            </Fragment>
          ))}
        </tbody></table>
        {products.length === 0 && <p className="p-6 text-center text-sm text-slate-500">No warehouse records.</p>}
      </div>
      {openingOpen && <OpeningStockForm onClose={() => setOpeningOpen(false)} onSaved={load} />}
    </div>
  );
}

function History({ title, rows }: { title: string; rows: any[] }) {
  return <div><div className="font-medium">{title}</div>{rows.length ? <pre className="mt-1 whitespace-pre-wrap rounded bg-slate-50 p-2">{JSON.stringify(rows, null, 2)}</pre> : <div className="mt-1 text-slate-500">No records.</div>}</div>;
}

function OpeningStockForm({ onClose, onSaved }: { onClose: () => void; onSaved: () => Promise<void> }) {
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10));
  const [reference, setReference] = useState("");
  const [variant, setVariant] = useState("");
  const [quantity, setQuantity] = useState("0");
  const [unitCost, setUnitCost] = useState("0");
  const [variants, setVariants] = useState<Variant[]>([]);
  useEffect(() => { api.get("/products/").then((response) => setVariants((response.data.results || response.data).flatMap((product: any) => product.variants))); }, []);
  async function save(event: FormEvent) {
    event.preventDefault();
    try {
      const response = await api.post("/opening-stock/", { date, reference, notes: "", lines: [{ variant: Number(variant), quantity, unit_cost: unitCost }] });
      await api.post(`/opening-stock/${response.data.id}/post/`);
      await onSaved(); toast.success("Opening stock posted."); onClose();
    } catch (error: any) { toast.error(error?.response?.data?.detail || "Unable to post opening stock."); }
  }
  return <div className="fixed inset-0 z-50 grid place-items-center bg-slate-900/40 p-4"><form onSubmit={save} className="w-full max-w-md space-y-3 rounded-lg bg-white p-5">
    <h2 className="text-lg font-semibold">Opening stock</h2>
    <Field id="opening-date" label="Opening Stock Date" required>
      <input id="opening-date" type="date" value={date} onChange={(event) => setDate(event.target.value)} className={controlClass} />
    </Field>
    <Field id="opening-reference" label="Opening Stock Reference" required>
      <input id="opening-reference" required value={reference} onChange={(event) => setReference(event.target.value)} placeholder="Example: OS-2026-001" className={controlClass} />
    </Field>
    <Field id="opening-variant" label="Product Variant" required>
      <select id="opening-variant" value={variant} onChange={(event) => setVariant(event.target.value)} className={controlClass}><option value="">Select variant</option>{variants.map((item) => <option key={item.id} value={item.id}>{item.name} ({item.sku})</option>)}</select>
    </Field>
    <Field id="opening-quantity" label="Opening Stock Quantity" description="The quantity already available when introducing an existing product. This is not a new purchase." required>
      <input id="opening-quantity" type="number" min="0" value={quantity} onChange={(event) => setQuantity(event.target.value)} className={controlClass} />
    </Field>
    <Field id="opening-cost" label="Opening Unit Cost (NPR)" required>
      <input id="opening-cost" type="number" min="0" value={unitCost} onChange={(event) => setUnitCost(event.target.value)} className={controlClass} />
    </Field>
    <div className="flex justify-end gap-2"><button type="button" onClick={onClose} className="rounded border px-4 py-2">Cancel</button><button className="rounded bg-evergreen-800 px-4 py-2 text-white">Post</button></div>
  </form></div>;
}
