import { useEffect, useState } from "react";
import { api } from "./api";

export default function Bookings() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function load() {
    try { setItems(await api("/api/bookings/me")); } catch (e) { setError(e.message); } finally { setLoading(false); }
  }
  useEffect(() => { load(); }, []);

  async function cancel(b) {
    if (!window.confirm(`Cancel your booking for ${b.event_name}?`)) return;
    try { await api(`/api/bookings/${b.id}/cancel`, { method: "POST" }); load(); } catch (e) { setError(e.message); }
  }

  if (loading) return <p className="text-slate-400">Loading...</p>;
  return (
    <div className="space-y-3">
      <h1 className="text-2xl font-bold">My Bookings</h1>
      {error && <p className="rounded-lg bg-red-500/20 p-3 text-red-300">{error}</p>}
      {items.length === 0 && <p className="text-slate-400">You have no bookings yet.</p>}
      {items.map((b) => {
        const canCancel = b.status === "confirmed" && new Date(b.event_starts_at) > new Date();
        return (
          <div key={b.id} className="flex flex-wrap items-center gap-4 rounded-2xl border border-slate-800 bg-slate-900 p-4">
            <div className="flex-1">
              <p className="font-semibold">{b.event_name}</p>
              <p className="text-sm text-slate-400">{new Date(b.event_starts_at).toLocaleString()} · {b.tickets} ticket(s) · ₹{b.total_price}</p>
            </div>
            <span className={`rounded-full px-3 py-1 text-xs ${b.status === "confirmed" ? "bg-emerald-500/20 text-emerald-300" : "bg-slate-700 text-slate-300"}`}>{b.status}</span>
            {canCancel && <button onClick={() => cancel(b)} className="rounded-lg border border-red-500/50 px-3 py-1 text-sm text-red-300">Cancel</button>}
          </div>
        );
      })}
    </div>
  );
}