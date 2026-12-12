import { useEffect, useState } from "react";
import { api } from "./api";

const BLANK = { code: "", name: "", venue: "", category: "", starts_at: "", price: "", seats_available: "" };
const field = "rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm";

const toLocalInput = (iso) => {
  const d = new Date(iso);
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 16);
};

export default function EventForm({ editing, onDone }) {
  const [form, setForm] = useState(BLANK);
  const [error, setError] = useState("");

  useEffect(() => {
    setForm(editing ? { ...editing, starts_at: toLocalInput(editing.starts_at) } : BLANK);
  }, [editing]);

  async function submit(e) {
    e.preventDefault();
    setError("");
    const body = {
      code: form.code, name: form.name, venue: form.venue, category: form.category,
      starts_at: new Date(form.starts_at).toISOString(),
      price: Number(form.price), seats_available: Number(form.seats_available),
    };
    try {
      await api(editing ? `/api/events/${editing.id}` : "/api/events", { method: editing ? "PUT" : "POST", body });
      setForm(BLANK);
      onDone();
    } catch (err) { setError(err.message); }
  }

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  return (
    <form onSubmit={submit} className="space-y-3 rounded-2xl border border-amber-500/30 bg-slate-900 p-4">
      <h2 className="font-semibold text-amber-300">{editing ? `Edit ${editing.name}` : "Add new event (admin)"}</h2>
      <div className="grid gap-2 sm:grid-cols-3">
        <input className={field} placeholder="Code" required value={form.code} onChange={set("code")} />
        <input className={field} placeholder="Name" required value={form.name} onChange={set("name")} />
        <input className={field} placeholder="Venue" required value={form.venue} onChange={set("venue")} />
        <input className={field} placeholder="Category" required value={form.category} onChange={set("category")} />
        <input className={field} type="datetime-local" required value={form.starts_at} onChange={set("starts_at")} />
        <input className={field} type="number" min="0" placeholder="Price" required value={form.price} onChange={set("price")} />
        <input className={field} type="number" min="0" placeholder="Seats" required value={form.seats_available} onChange={set("seats_available")} />
      </div>
      {error && <p className="text-sm text-red-400">{error}</p>}
      <div className="flex gap-2">
        <button className="rounded-lg bg-amber-500 px-4 py-2 text-sm font-semibold text-slate-900">{editing ? "Save changes" : "Add event"}</button>
        {editing && <button type="button" className="text-sm text-slate-400" onClick={onDone}>Cancel edit</button>}
      </div>
    </form>
  );
}