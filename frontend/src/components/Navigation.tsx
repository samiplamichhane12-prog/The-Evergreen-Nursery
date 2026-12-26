import type { LucideIcon } from "lucide-react";

export function Navigation({ items, active, collapsed, onNavigate }: {
  items: { label: string; icon: LucideIcon }[];
  active: string;
  collapsed: boolean;
  onNavigate: (label: string) => void;
}) {
  return (
    <nav className="flex-1 space-y-1 overflow-y-auto p-2">
      {items.map(({ label, icon: Icon }) => (
        <button key={label} onClick={() => onNavigate(label)} title={collapsed ? label : undefined}
          className={`flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm ${active === label ? "bg-evergreen-50 text-evergreen-900" : "text-slate-600 hover:bg-slate-100"}`}>
          <Icon size={19} className="shrink-0" />
          {!collapsed && <span>{label}</span>}
        </button>
      ))}
    </nav>
  );
}
