import { useEffect, useState } from "react";
import { api } from "./api";
import EventForm from "./EventForm";

const EMPTY = { name: "", venue: "", category: "", date_from: "", date_to: "", min_price: "", max_price: "" };
const field = "rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm";

export default function Events({ isAdmin }) {
  const [events, setEvents] = useState([]);
  const [filters, setFilters] = useState(EMPTY);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [booking, setBooking] = useState(null);
  const [tickets, setTickets] = useState(1);
  const [editing, setEditing] = useState(null);

  async function load(f = filters) {
    setLoading(true); setError("");
    const params = new URLSearchParams();
    Object.entries(f).forEach(([k, v]) => {
      if (v !== "") params.set(k, k === "date_to" ? v + "T23:59:59" : v);
    });
    try {
      setEvents(await api(params.toString() ? `/api/events/search?${params}` : "/api/events"));
    } catch (e) { setError(e.message); } finally { setLoading(false); }
  }
  useEffect(() => { load(); }, []);

  async function confirmBook() {
    try {
      await api(`/api/events/${booking.id}/book`, { method: "POST", body: { tickets: Number(tickets) } });
      setNotice(`Booked ${tickets} ticket(s) for ${booking.name}!`);
      setBooking(null); setTickets(1); load();
    } catch (e) { setError(e.message); }
  }

  async function remove(ev) {
    if (!window.confirm(`Delete "${ev.name}"?`)) return;
    try { await api(`/api/events/${ev.id}`, { method: "DELETE" }); load(); } catch (e) { setError(e.message); }
  }

  async function addSeats(ev) {
    const seats = Number(window.prompt("How many seats to add?"));
    if (!seats) return;
    try { await api(`/api/events/${ev.id}/add-seats`, { method: "POST", body: { seats } }); load(); }
    catch (e) { setError(e.message); }
  }

  return (
    <div className="space-y-6">
      <form onSubmit={(e) => { e.preventDefault(); load(); }} className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
        {["name", "venue", "category"].map((k) => (
          <input key={k} className={field} placeholder={k[0].toUpperCase() + k.slice(1)} value={filters[k]}
            onChange={(e) => setFilters({ ...filters, [k]: e.target.value })} />
        ))}
        <input className={field} type="date" value={filters.date_from} onChange={(e) => setFilters({ ...filters, date_from: e.target.value })} />
        <input className={field} type="date" value={filters.date_to} onChange={(e) => setFilters({ ...filters, date_to: e.target.value })} />
        <input className={field} type="number" min="0" placeholder="Min price" value={filters.min_price} onChange={(e) => setFilters({ ...filters, min_price: e.target.value })} />
        <input className={field} type="number" min="0" placeholder="Max price" value={filters.max_price} onChange={(e) => setFilters({ ...filters, max_price: e.target.value })} />
        <div className="flex gap-2">
          <button className="flex-1 rounded-lg bg-indigo-500 px-3 py-2 text-sm font-semibold hover:bg-indigo-400">Search</button>
          <button type="button" className="rounded-lg border border-slate-700 px-3 py-2 text-sm"
            onClick={() => { setFilters(EMPTY); load(EMPTY); }}>Clear</button>
        </div>
      </form>

      {isAdmin && <EventForm editing={editing} onDone={() => { setEditing(null); load(); }} />}
      {notice && <p className="rounded-lg bg-emerald-500/20 p-3 text-emerald-300">{notice}</p>}
      {error && <p className="rounded-lg bg-red-500/20 p-3 text-red-300">{error}</p>}
      {loading && <p className="text-slate-400">Loading events...</p>}
      {!loading && events.length === 0 && <p className="text-slate-400">No events found.</p>}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {events.map((ev) => {
          const started = new Date(ev.starts_at) <= new Date();
          const soldOut = ev.seats_available === 0;
          return (
            <div key={ev.id} className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900 p-5">
              <span className="mb-2 w-fit rounded-full bg-indigo-500/20 px-2 py-0.5 text-xs text-indigo-300">{ev.category}</span>
              <h3 className="text-lg font-semibold">{ev.name}</h3>
              <p className="text-sm text-slate-400">{ev.venue} · {ev.code}</p>
              <p className="mt-2 text-sm">{new Date(ev.starts_at).toLocaleString()}</p>
              <p className="mt-1 text-sm text-slate-300">₹{ev.price} · {ev.seats_available} seats left</p>
              <button
                disabled={started || soldOut}
                onClick={() => { setBooking(ev); setTickets(1); setNotice(""); }}
                className="mt-4 rounded-lg bg-indigo-500 py-2 font-semibold hover:bg-indigo-400 disabled:cursor-not-allowed disabled:bg-slate-700 disabled:text-slate-400">
                {started ? "Started" : soldOut ? "Sold out" : "Book"}
              </button>
              {isAdmin && (
                <div className="mt-2 flex gap-2 text-xs">
                  <button className="rounded border border-slate-600 px-2 py-1" onClick={() => setEditing(ev)}>Edit</button>
                  <button className="rounded border border-slate-600 px-2 py-1" onClick={() => addSeats(ev)}>+ Seats</button>
                  <button className="rounded border border-red-500/50 px-2 py-1 text-red-300" onClick={() => remove(ev)}>Delete</button>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {booking && (
        <div className="fixed inset-0 flex items-center justify-center bg-black/60 p-4">
          <div className="w-full max-w-sm space-y-4 rounded-2xl bg-slate-900 p-6">
            <h2 className="text-xl font-bold">Book {booking.name}</h2>
            <label className="block text-sm">Tickets (max {booking.seats_available})
              <input type="number" min="1" max={booking.seats_available} value={tickets}
                onChange={(e) => setTickets(e.target.value)} className={field + " mt-1 w-full"} />
            </label>
            <p className="text-slate-300">Total: ₹{booking.price * (Number(tickets) || 0)}</p>
            <div className="flex gap-2">
              <button onClick={confirmBook} className="flex-1 rounded-lg bg-indigo-500 py-2 font-semibold">Confirm</button>
              <button onClick={() => setBooking(null)} className="rounded-lg border border-slate-700 px-4">Cancel</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}