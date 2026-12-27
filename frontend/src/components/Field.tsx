import type { ReactNode } from "react";

export function Field({
  id,
  label,
  description,
  error,
  required,
  children,
  className = "",
}: {
  id: string;
  label: string;
  description?: string;
  error?: string;
  required?: boolean;
  children: ReactNode;
  className?: string;
}) {
  return (
    <div className={`space-y-1 ${className}`}>
      <label htmlFor={id} className="block text-sm font-medium text-slate-800">
        {label}{required && <span className="ml-1 text-red-600" aria-hidden="true">*</span>}
        {required && <span className="sr-only"> (required)</span>}
      </label>
      {description && <p id={`${id}-description`} className="text-xs leading-5 text-slate-500">{description}</p>}
      {children}
      {error && <p id={`${id}-error`} className="text-xs font-medium text-red-600" role="alert">{error}</p>}
    </div>
  );
}

export const controlClass = "w-full min-h-10 rounded border border-slate-300 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-evergreen-700";
