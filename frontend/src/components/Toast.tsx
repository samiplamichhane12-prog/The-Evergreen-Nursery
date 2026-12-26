import { Toaster, toast } from "sonner";

export { toast };
export function ToastProvider() {
  return <Toaster richColors position="top-right" />;
}
