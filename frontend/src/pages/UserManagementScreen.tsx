import { useEffect, useState } from "react";
import { api, getCollection } from "../api";
import { toast } from "../components/Toast";

export default function UserManagementScreen() {
  const [users, setUsers] = useState<any[]>([]);
  const [roles, setRoles] = useState<any[]>([]);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("");

  async function load() {
    setUsers(await getCollection<any>("/auth/users/"));
    setRoles(await getCollection<any>("/auth/roles/"));
  }
  useEffect(() => { load().catch(() => toast.error("Unable to load users.")); }, []);

  async function createUser() {
    await api.post("/auth/users/", { username, password, is_active: true, role: role ? Number(role) : null });
    setUsername(""); setPassword(""); await load(); toast.success("User created.");
  }

  return <div className="space-y-6">
    <div><h1 className="text-2xl font-semibold">User Management</h1><p className="text-sm text-slate-500">2–5 configurable ERP users</p></div>
    <section className="rounded-lg border bg-white p-4">
      <h2 className="font-medium">Create user</h2>
      <div className="mt-3 grid gap-2 md:grid-cols-4">
        <input value={username} onChange={(event) => setUsername(event.target.value)} placeholder="Username" className="rounded border px-3 py-2" />
        <input type="password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Password" className="rounded border px-3 py-2" />
        <select value={role} onChange={(event) => setRole(event.target.value)} className="rounded border px-3 py-2"><option value="">Role</option>{roles.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select>
        <button onClick={createUser} className="rounded bg-evergreen-800 px-3 text-white">Create</button>
      </div>
    </section>
    <section className="overflow-x-auto rounded-lg border bg-white">
      <table className="w-full text-sm"><thead className="bg-slate-50 text-left"><tr><th className="p-3">Username</th><th>Role</th><th>Status</th><th /></tr></thead><tbody>{users.map((user) => <tr key={user.id} className="border-t"><td className="p-3">{user.username}</td><td>{user.role || "—"}</td><td>{user.is_active ? "Active" : "Inactive"}</td><td><button onClick={async () => { await api.patch(`/auth/users/${user.id}/`, { is_active: !user.is_active }); await load(); }} className="underline">{user.is_active ? "Deactivate" : "Activate"}</button></td></tr>)}</tbody></table>
    </section>
  </div>;
}
