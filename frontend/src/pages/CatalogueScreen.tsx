import { FormEvent, useEffect, useState } from "react";
import { api, getCollection } from "../api";
import { SearchableDropdown } from "../components/SearchableDropdown";
import { toast } from "../components/Toast";
import { Field, controlClass } from "../components/Field";

type Category = { id: number; name: string; description: string; is_active: boolean };
type Variant = { id?: number; sku: string; name: string; plant_variety?: string; size?: string; color?: string; gradient_stops?: { value: string; position: number }[]; attributes?: Record<string, unknown>; is_active?: boolean };
type Product = { id: number; name: string; sku: string; category: number; description: string; image: string; is_active: boolean; variants: Variant[] };
type Attribute = { id: number; name: string; code: string; attribute_type: string; allow_custom_options: boolean; is_active: boolean; options: { id: number; label: string; value: string; is_active: boolean }[] };

export default function CatalogueScreen() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [attributes, setAttributes] = useState<Attribute[]>([]);
  const [categoryName, setCategoryName] = useState("");
  const [search, setSearch] = useState("");
  const [selectedProduct, setSelectedProduct] = useState("");
  const [formOpen, setFormOpen] = useState(false);
  const [attributeName, setAttributeName] = useState("");
  const [attributeCode, setAttributeCode] = useState("");
  const [attributeType, setAttributeType] = useState("text");
  const [attributeOptions, setAttributeOptions] = useState("");

  async function load() {
    const [categoryRows, productRows, attributeRows] = await Promise.all([
      getCollection<Category>("/categories/"),
      getCollection<Product>("/products/"),
      getCollection<Attribute>("/catalogue/attributes/"),
    ]);
    setCategories(categoryRows);
    setProducts(productRows);
    setAttributes(attributeRows);
  }

  useEffect(() => { load().catch(() => toast.error("Unable to load catalogue.")); }, []);

  async function createCategory(event: FormEvent) {
    event.preventDefault();
    if (!categoryName.trim()) return;
    if (categories.some((category) => category.name.toLowerCase() === categoryName.trim().toLowerCase())) {
      toast.error("A category with that name already exists.");
      return;
    }
    await api.post("/categories/", { name: categoryName.trim(), description: "", is_active: true });
    setCategoryName("");
    await load();
    toast.success("Category created.");
  }

  async function createAttribute(event: FormEvent) {
    event.preventDefault();
    if (!attributeName.trim() || !attributeCode.trim()) return;
    const attributeResponse = await api.post("/catalogue/attributes/", {
      name: attributeName.trim(),
      code: attributeCode.trim().toLowerCase().replace(/[^a-z0-9]+/g, "_"),
      attribute_type: attributeType,
      unit: "",
      allow_custom_options: true,
      is_required: false,
      is_active: true,
    });
    if (["select", "multi_select"].includes(attributeType)) {
      await Promise.all(attributeOptions.split(",").map((option, index) => {
        const label = option.trim();
        return label ? api.post("/catalogue/options/", {
          attribute: attributeResponse.data.id,
          label,
          value: label.toLowerCase().replace(/[^a-z0-9]+/g, "_"),
          is_active: true,
          sort_order: index,
        }) : Promise.resolve();
      }));
    }
    setAttributeName("");
    setAttributeCode("");
    setAttributeOptions("");
    await load();
    toast.success("Attribute created.");
  }

  const filtered = products.filter((product) =>
    `${product.name} ${product.sku} ${product.variants.map((variant) => `${variant.name} ${variant.sku}`).join(" ")}`.toLowerCase().includes(search.toLowerCase()),
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div><h1 className="text-2xl font-semibold">Universal Product Catalogue</h1><p className="text-sm text-slate-500">Plants and nursery products</p></div>
        <button onClick={() => setFormOpen(true)} className="rounded bg-evergreen-800 px-4 py-2 text-sm text-white">New product</button>
      </div>

      <section className="grid gap-4 rounded-lg border bg-white p-4 lg:grid-cols-[1fr_1fr]">
        <div>
          <h2 className="font-medium">Categories</h2>
          <form onSubmit={createCategory} className="mt-3 flex gap-2">
            <label htmlFor="category-name" className="sr-only">Category Name</label>
            <input id="category-name" value={categoryName} onChange={(event) => setCategoryName(event.target.value)} placeholder="New category" className={`flex-1 ${controlClass}`} />
            <button className="rounded border px-3 py-2">Add</button>
          </form>
          <div className="mt-3 flex flex-wrap gap-2">
            {categories.map((category) => (
              <span key={category.id} className={`flex items-center gap-2 rounded-full bg-evergreen-50 px-3 py-1 text-xs text-evergreen-900 ${category.is_active ? "" : "opacity-50"}`}>
                {category.name}
                <button type="button" onClick={async () => {
                  const name = window.prompt("Category name", category.name);
                  if (name?.trim()) {
                    await api.patch(`/categories/${category.id}/`, { name: name.trim() });
                    await load();
                  }
                }}>Edit</button>
                <button type="button" onClick={async () => {
                  await api.patch(`/categories/${category.id}/`, { is_active: !category.is_active });
                  await load();
                }}>{category.is_active ? "Deactivate" : "Activate"}</button>
              </span>
            ))}
          </div>
        </div>
        <div>
          <h2 className="font-medium">Attributes</h2>
          <form onSubmit={createAttribute} className="mt-3 grid gap-2 sm:grid-cols-2">
            <input value={attributeName} onChange={(event) => setAttributeName(event.target.value)} placeholder="Attribute name" className="rounded border px-3 py-2" />
            <input value={attributeCode} onChange={(event) => setAttributeCode(event.target.value)} placeholder="Code" className="rounded border px-3 py-2" />
            <select value={attributeType} onChange={(event) => setAttributeType(event.target.value)} className="rounded border px-3 py-2">
              <option value="text">Text</option><option value="number">Number</option><option value="select">Select</option><option value="multi_select">Multi-select</option><option value="boolean">Boolean</option>
            </select>
            {["select", "multi_select"].includes(attributeType) && <input value={attributeOptions} onChange={(event) => setAttributeOptions(event.target.value)} placeholder="Options, comma separated" className="rounded border px-3 py-2" />}
            <button className="rounded border px-3 py-2 sm:col-span-2">Add attribute</button>
          </form>
          <div className="mt-3 flex flex-wrap gap-2">
            {attributes.map((attribute) => (
              <span key={attribute.id} className={`flex items-center gap-2 rounded border px-3 py-1 text-xs ${attribute.is_active ? "" : "opacity-50"}`}>
                {attribute.name} · {attribute.attribute_type}
                <button type="button" onClick={async () => {
                  const name = window.prompt("Attribute name", attribute.name);
                  if (name?.trim()) {
                    await api.patch(`/catalogue/attributes/${attribute.id}/`, { name: name.trim() });
                    await load();
                  }
                }}>Edit</button>
                <button type="button" onClick={async () => {
                  await api.patch(`/catalogue/attributes/${attribute.id}/`, { is_active: !attribute.is_active });
                  await load();
                }}>{attribute.is_active ? "Deactivate" : "Activate"}</button>
                {attribute.options?.map((option) => (
                  <span key={option.id} className="ml-2 rounded bg-slate-100 px-2">
                    {option.label}
                    <button type="button" onClick={async () => {
                      const label = window.prompt("Option label", option.label);
                      if (label?.trim()) {
                        await api.patch(`/catalogue/options/${option.id}/`, { label: label.trim() });
                        await load();
                      }
                    }}> Edit</button>
                    <button type="button" onClick={async () => {
                      await api.patch(`/catalogue/options/${option.id}/`, { is_active: !option.is_active });
                      await load();
                    }}> {option.is_active ? "Off" : "On"}</button>
                  </span>
                ))}
              </span>
            ))}
            {attributes.length === 0 && <p className="text-sm text-slate-500">No attributes configured.</p>}
          </div>
        </div>
      </section>

      <section className="space-y-3">
        <div className="grid gap-3 md:grid-cols-2">
          <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search product or SKU…" className="rounded border bg-white px-3 py-2" />
          <SearchableDropdown options={products.flatMap((product) => product.variants.map((variant) => ({ value: String(variant.id), label: `${product.name} — ${variant.name} (${variant.sku})` })))} value={selectedProduct} onChange={setSelectedProduct} placeholder="Search and select a variant…" onQuickCreate={() => setFormOpen(true)} />
        </div>
        <div className="overflow-x-auto rounded-lg border bg-white">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left"><tr><th className="px-4 py-3">Product</th><th>SKU</th><th>Category</th><th>Variants</th><th>Status</th></tr></thead>
            <tbody>{filtered.map((product) => (
              <tr key={product.id} className="border-t">
                <td className="px-4 py-3 font-medium">{product.name}</td><td>{product.sku}</td><td>{categories.find((category) => category.id === product.category)?.name || "—"}</td><td>{product.variants.map((variant) => variant.sku).join(", ")}</td>
                <td>
                  <div className="flex items-center gap-2">
                    <span>{product.is_active ? "Active" : "Inactive"}</span>
                    <button type="button" onClick={async () => {
                      const name = window.prompt("Product name", product.name);
                      if (name?.trim()) {
                        await api.patch(`/products/${product.id}/`, { name: name.trim() });
                        await load();
                      }
                    }} className="underline">Edit</button>
                    <button type="button" onClick={async () => {
                      await api.patch(`/products/${product.id}/`, { is_active: !product.is_active });
                      await load();
                    }} className="underline">{product.is_active ? "Deactivate" : "Activate"}</button>
                  </div>
                </td>
              </tr>
            ))}</tbody>
          </table>
          {filtered.length === 0 && <p className="p-6 text-center text-sm text-slate-500">No catalogue products found.</p>}
        </div>
      </section>
      {formOpen && <ProductForm categories={categories} onClose={() => setFormOpen(false)} onSaved={load} />}
    </div>
  );
}

function ProductForm({ categories, onClose, onSaved }: { categories: Category[]; onClose: () => void; onSaved: () => Promise<void> }) {
  const [name, setName] = useState("");
  const [sku, setSku] = useState("");
  const [category, setCategory] = useState(String(categories[0]?.id || ""));
  const [description, setDescription] = useState("");
  const [image, setImage] = useState("");
  const [variantSku, setVariantSku] = useState("");
  const [variantName, setVariantName] = useState("");
  const [size, setSize] = useState("");
  const [plantVariety, setPlantVariety] = useState("");
  const [gradientStops, setGradientStops] = useState("#16794b@0,#94a3b8@100");

  async function save(event: FormEvent) {
    event.preventDefault();
    try {
      const stops = gradientStops.split(",").map((item) => {
        const [value, position] = item.trim().split("@");
        return { value, position: Number(position || 0) };
      }).filter((stop) => /^#[0-9a-f]{6}$/i.test(stop.value));
      await api.post("/products/", {
        name, sku, category: Number(category), description, image, is_active: true,
        variants: [{ sku: variantSku, name: variantName || size || "Default", size, plant_variety: plantVariety, attributes: {}, gradient_stops: stops }],
      });
      await onSaved();
      toast.success("Product created.");
      onClose();
    } catch (error: any) {
      toast.error(error?.response?.data?.detail || "Unable to create product.");
    }
  }

  return (
    <div className="fixed inset-0 z-50 grid place-items-center bg-slate-900/40 p-4">
      <form onSubmit={save} className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-lg bg-white p-5 shadow-xl">
        <div className="flex items-center justify-between"><h2 className="text-lg font-semibold">New product</h2><button type="button" onClick={onClose}>Close</button></div>
        <div className="mt-4 grid gap-3 md:grid-cols-2">
          <Field id="product-name" label="Product Name" required description="The main name customers and staff use to identify this product.">
            <input id="product-name" required value={name} onChange={(event) => setName(event.target.value)} placeholder="Example: Pink Rose" className={controlClass} />
          </Field>
          <Field id="product-sku" label="Product SKU" required description="A unique catalogue reference for this product.">
            <input id="product-sku" required value={sku} onChange={(event) => setSku(event.target.value)} placeholder="Example: ROSE-PINK" className={controlClass} />
          </Field>
          <Field id="product-category" label="Category" required>
            <select id="product-category" value={category} onChange={(event) => setCategory(event.target.value)} className={controlClass}>{categories.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select>
          </Field>
          <Field id="product-image" label="Image URL" description="Optional image address shown in the catalogue.">
            <input id="product-image" value={image} onChange={(event) => setImage(event.target.value)} placeholder="https://" className={controlClass} />
          </Field>
          <Field id="product-description" label="Product Description" description="Useful details such as appearance, intended use or care." className="md:col-span-2">
            <textarea id="product-description" value={description} onChange={(event) => setDescription(event.target.value)} placeholder="Example: Indoor flowering plant with pink blooms." className={controlClass} />
          </Field>
          <Field id="variant-sku" label="Variant SKU" required description="A unique stock/SKU reference for this exact variant.">
            <input id="variant-sku" required value={variantSku} onChange={(event) => setVariantSku(event.target.value)} placeholder="Example: ROSE-PINK-M" className={controlClass} />
          </Field>
          <Field id="variant-name" label="Variant Name">
            <input id="variant-name" value={variantName} onChange={(event) => setVariantName(event.target.value)} placeholder="Example: Medium Pink" className={controlClass} />
          </Field>
          <Field id="variant-size" label="Product Size" description="Use Small, Medium, Large or enter a custom size.">
            <input id="variant-size" value={size} onChange={(event) => setSize(event.target.value)} placeholder="Small, Medium, Large or custom" className={controlClass} />
          </Field>
          <Field id="plant-variety" label="Plant Variety">
            <input id="plant-variety" value={plantVariety} onChange={(event) => setPlantVariety(event.target.value)} placeholder="Example: Hybrid tea" className={controlClass} />
          </Field>
          <Field id="gradient-stops" label="Gradient Colour Stops" description="Optional format: colour@position, separated by commas." className="md:col-span-2">
            <input id="gradient-stops" value={gradientStops} onChange={(event) => setGradientStops(event.target.value)} placeholder="#16794b@0,#94a3b8@100" className={controlClass} />
          </Field>
        </div>
        <div className="mt-5 flex justify-end gap-2"><button type="button" onClick={onClose} className="rounded border px-4 py-2">Cancel</button><button className="rounded bg-evergreen-800 px-4 py-2 text-white">Save product</button></div>
      </form>
    </div>
  );
}
