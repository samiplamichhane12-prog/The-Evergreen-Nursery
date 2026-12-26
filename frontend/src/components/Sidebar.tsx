import type { ReactNode } from "react";

export function Sidebar({ collapsed, children }: { collapsed: boolean; children: ReactNode }) {
  return (
    <aside className={`fixed inset-y-0 left-0 z-40 hidden bg-white shadow-sm md:block ${collapsed ? "w-16" : "w-64"}`}>
      {children}
    </aside>
  );
}
