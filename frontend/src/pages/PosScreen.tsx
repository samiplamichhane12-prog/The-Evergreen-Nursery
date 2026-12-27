import { useEffect, useState } from "react";
import { api, getCollection } from "../api";
import { toast } from "../components/Toast";
import { Field, controlClass } from "../components/Field";

type Variant = { id: number; sku: string; name: string; stock_quantity: string };
type Product = { id: number; name: string; variants: Variant[] };
type CartLine = { variant: Variant; productName: string; quantity: number; markedPrice: number; sellingPrice: number; discount: number };

export default function PosScreen() {
  const [products, setProducts] = useState<Product[]>([]);
  const [search, setSearch] = useState("");
  const [cart, setCart] = useState<CartLine[]>([]);
  const [billDiscount, setBillDiscount] = useState("0");
  const [paymentMethod, setPaymentMethod] = useState("cash");
  const [paidAmount, setPaidAmount] = useState("");
  const [customerName, setCustomerName] = useState("");
  const [customerPhone, setCustomerPhone] = useState("");
  const [customerAddress, setCustomerAddress] = useState("");
  const [customerNotes, setCustomerNotes] = useState("");
  const [sales, setSales] = useState<any[]>([]);
  const [billSearch, setBillSearch] = useState("");

  async function load() {
    setProducts(await getCollection<Product>("/products/"));
    setSales(await getCollection<any>("/sales/sales/"));
  }
  useEffect(() => { load().catch(() => toast.error("Unable to load POS.")); }, []);

  const matches = products.flatMap((product) => product.variants.map((variant) => ({ product, variant }))).filter(({ product, variant }) =>
    `${product.name} ${variant.name} ${variant.sku}`.toLowerCase().includes(search.toLowerCase()),
  );

  function add({ product, variant }: { product: Product; variant: Variant }) {
    if (cart.some((line) => line.variant.id === variant.id)) return;
    setCart((lines) => [...lines, { variant, productName: product.name, quantity: 1, markedPrice: 0, sellingPrice: 0, discount: 0 }]);
  }

  const gross = cart.reduce((sum, line) => sum + line.quantity * line.sellingPrice, 0);
  const itemDiscount = cart.reduce((sum, line) => sum + line.discount, 0);
  const discount = itemDiscount + Number(billDiscount || 0);
  const net = Math.max(gross - discount, 0);

  async function confirmSale() {
    if (!cart.length) return;
    try {
      const number = `POS-${Date.now()}`;
      let customer: number | null = null;
      if (customerName.trim()) {
        const customers = await getCollection<any>("/sales/customers/");
        const existing = customers.find((item: any) => item.name.toLowerCase() === customerName.trim().toLowerCase() && (!customerPhone || item.phone === customerPhone));
        if (existing) customer = existing.id;
        else {
          const created = await api.post("/sales/customers/", {
            name: customerName.trim(), phone: customerPhone, address: customerAddress, notes: customerNotes, is_active: true,
          });
          customer = created.data.id;
        }
      }
      const draft = await api.post("/sales/sales/", {
        number,
        customer,
        date: new Date().toISOString().slice(0, 10),
        bill_discount: billDiscount,
        notes: customerName ? `Walk-in customer: ${customerName}` : "",
        lines: cart.map((line) => ({
          variant: line.variant.id,
          quantity: line.quantity,
          unit_price: line.sellingPrice,
          discount: line.discount,
          tax: "0",
        })),
      });
      const total = Number(draft.data.total || net);
      const paid = paidAmount === "" ? total : Number(paidAmount);
      const credit = Math.max(total - paid, 0);
      const payments = [];
      if (paid > 0) payments.push({ method: paymentMethod, amount: paid });
      if (credit > 0) payments.push({ method: "credit", amount: credit });
      if (!payments.length) payments.push({ method: "credit", amount: total });
      await api.post(`/sales/sales/${draft.data.id}/post/`, { payments });
      toast.success(`Sale ${number} posted.`);
      setCart([]);
      setPaidAmount("");
      await load();
    } catch (error: any) {
      toast.error(error?.response?.data?.detail || error?.response?.data?.errors || "Unable to post sale.");
    }
  }

  function printReceipt() {
    window.print();
  }

  return (
    <div className="grid gap-4 lg:grid-cols-[1fr_380px]">
      <div className="space-y-4">
        <div><h1 className="text-2xl font-semibold">Sales / POS</h1><p className="text-sm text-slate-500">Nursery point of sale</p></div>
        <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search product, variant or SKU…" className="w-full rounded border bg-white px-3 py-2" />
        <div className="grid gap-2 sm:grid-cols-2">
          {matches.map(({ product, variant }) => (
            <button key={variant.id} onClick={() => add({ product, variant })} className="rounded border bg-white p-3 text-left hover:border-evergreen-700">
              <div className="font-medium">{product.name}</div><div className="text-sm text-slate-500">{variant.name} · {variant.sku}</div><div className="mt-1 text-xs">Available: {variant.stock_quantity}</div>
            </button>
          ))}
        </div>
        <section className="rounded-lg border bg-white p-4">
          <h2 className="font-medium">Sales history / reprint</h2>
          <input value={billSearch} onChange={(event) => setBillSearch(event.target.value)} placeholder="Search bill number…" className="mt-2 w-full rounded border px-3 py-2" />
          <div className="mt-2 max-h-52 overflow-y-auto divide-y">
            {sales.filter((sale) => sale.number.toLowerCase().includes(billSearch.toLowerCase())).map((sale) => <div key={sale.id} className="flex items-center justify-between py-2 text-sm"><span>{sale.number} · NPR {sale.total}</span><a className="underline" href={`/api/sales/sales/${sale.id}/pdf/`} target="_blank">PDF</a></div>)}
          </div>
        </section>
      </div>
      <aside className="rounded-lg border bg-white p-4">
        <h2 className="font-medium">Cart</h2>
        <Field id="pos-customer-name" label="Customer Name" description="Optional. Leave blank for a walk-in customer." className="mt-3">
          <input id="pos-customer-name" value={customerName} onChange={(event) => setCustomerName(event.target.value)} placeholder="Enter customer name" className={controlClass} />
        </Field>
        <Field id="pos-customer-phone" label="Customer Phone" className="mt-2">
          <input id="pos-customer-phone" value={customerPhone} onChange={(event) => setCustomerPhone(event.target.value)} placeholder="Example: 98XXXXXXXX" className={controlClass} />
        </Field>
        <Field id="pos-customer-address" label="Customer Address" className="mt-2">
          <input id="pos-customer-address" value={customerAddress} onChange={(event) => setCustomerAddress(event.target.value)} placeholder="Enter address" className={controlClass} />
        </Field>
        <Field id="pos-customer-notes" label="Customer Notes" className="mt-2">
          <textarea id="pos-customer-notes" value={customerNotes} onChange={(event) => setCustomerNotes(event.target.value)} placeholder="Enter useful customer or delivery notes" className={controlClass} />
        </Field>
        <div className="mt-3 space-y-3">
          {cart.map((line, index) => (
            <div key={line.variant.id} className="rounded border p-2">
              <div className="flex justify-between"><div><div className="font-medium">{line.productName}</div><div className="text-xs">{line.variant.name} · {line.variant.sku}</div></div><button onClick={() => setCart((lines) => lines.filter((_, i) => i !== index))}>Remove</button></div>
              <div className="mt-2 grid grid-cols-2 gap-2 text-xs">
                <label>Qty<input type="number" min="1" value={line.quantity} onChange={(event) => setCart((lines) => lines.map((item, i) => i === index ? { ...item, quantity: Number(event.target.value) } : item))} className="w-full rounded border px-2 py-1" /></label>
                <label>Selling<input type="number" value={line.sellingPrice} onChange={(event) => setCart((lines) => lines.map((item, i) => i === index ? { ...item, sellingPrice: Number(event.target.value) } : item))} className="w-full rounded border px-2 py-1" /></label>
                <label>Marked<input type="number" value={line.markedPrice} onChange={(event) => setCart((lines) => lines.map((item, i) => i === index ? { ...item, markedPrice: Number(event.target.value) } : item))} className="w-full rounded border px-2 py-1" /></label>
                <label>Discount<input type="number" value={line.discount} onChange={(event) => setCart((lines) => lines.map((item, i) => i === index ? { ...item, discount: Number(event.target.value) } : item))} className="w-full rounded border px-2 py-1" /></label>
              </div>
            </div>
          ))}
        </div>
        <Field id="pos-bill-discount" label="Bill Discount (NPR)" description="A discount applied to the entire bill rather than an individual product." className="mt-3">
          <input id="pos-bill-discount" type="number" min="0" value={billDiscount} onChange={(event) => setBillDiscount(event.target.value)} className={controlClass} />
        </Field>
        <div className="mt-4 space-y-1 text-sm"><div className="flex justify-between"><span>Gross</span><b>{gross.toFixed(2)}</b></div><div className="flex justify-between"><span>Discount</span><b>{discount.toFixed(2)}</b></div><div className="flex justify-between"><span>Net</span><b>NPR {net.toFixed(2)}</b></div></div>
        <Field id="pos-payment-method" label="Payment Method" description="Choose how the customer is paying now." className="mt-4">
          <select id="pos-payment-method" value={paymentMethod} onChange={(event) => setPaymentMethod(event.target.value)} className={controlClass}>
            <option value="cash">Cash — Money received in cash.</option>
            <option value="bank">Bank — Payment through a bank account.</option>
            <option value="digital">Digital Wallet — Payment through a supported digital service.</option>
          </select>
        </Field>
        <Field id="pos-paid" label="Customer Payment (NPR)" description="Amount received now. Any remaining balance is recorded as receivable." className="mt-2">
          <input id="pos-paid" type="number" min="0" value={paidAmount} onChange={(event) => setPaidAmount(event.target.value)} placeholder={`Blank pays NPR ${net.toFixed(2)}; enter less for partial payment or credit`} className={controlClass} />
        </Field>
        <button onClick={confirmSale} className="mt-4 w-full rounded bg-evergreen-800 px-4 py-2 text-white">Confirm sale</button>
        <button onClick={printReceipt} className="mt-2 w-full rounded border px-4 py-2">Print receipt</button>
      </aside>
    </div>
  );
}
