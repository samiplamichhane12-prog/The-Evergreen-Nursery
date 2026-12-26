import type { InputHTMLAttributes, ReactNode } from "react";

export function FormField({ label, error, children, ...inputProps }: {
  label: string;
  error?: string;
  children?: ReactNode;
} & InputHTMLAttributes<HTMLInputElement>) {
  return (
    <label className="block text-sm">
      <span className="font-medium">{label}</span>
      {children ?? <input {...inputProps} className="mt-1 w-full rounded border border-slate-300 bg-white px-3 py-2" />}
      {error && <span className="mt-1 block text-xs text-red-600">{error}</span>}
    </label>
  );
}
