import { useMemo, useState } from "react";

export function SearchableDropdown({ options, value, onChange, placeholder = "Select…", onQuickCreate }: {
  options: { value: string; label: string }[];
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  onQuickCreate?: () => void;
}) {
  const [query, setQuery] = useState("");
  const filtered = useMemo(() => options.filter((option) => option.label.toLowerCase().includes(query.toLowerCase())), [options, query]);
  return (
    <div className="relative">
      <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder={placeholder} className="w-full rounded border px-3 py-2" />
      {query && <div className="absolute z-20 mt-1 max-h-48 w-full overflow-y-auto rounded border bg-white shadow">
        {filtered.map((option) => <button type="button" key={option.value} onClick={() => { onChange(option.value); setQuery(option.label); }} className="block w-full px-3 py-2 text-left text-sm hover:bg-slate-50">{option.label}</button>)}
        {onQuickCreate && <button type="button" onClick={onQuickCreate} className="block w-full border-t px-3 py-2 text-left text-sm font-medium text-evergreen-800">Quick create product</button>}
      </div>}
      {value && <input type="hidden" value={value} />}
    </div>
  );
}
