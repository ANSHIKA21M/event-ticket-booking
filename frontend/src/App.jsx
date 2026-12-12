import { useState } from "react";
import { roleOf } from "./api";
import Auth from "./Auth";
import Events from "./Events";
import Bookings from "./Bookings";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [page, setPage] = useState("events");

  if (!token) {
    return <Auth onLogin={(t) => { localStorage.setItem("token", t); setToken(t); }} />;
  }
  const isAdmin = roleOf(token) === "admin";
  const logout = () => { localStorage.removeItem("token"); setToken(null); };
  const tab = (name) =>
    `rounded-full px-4 py-1.5 text-sm font-medium ${page === name ? "bg-indigo-500 text-white" : "text-slate-300 hover:bg-slate-800"}`;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <nav className="flex flex-wrap items-center gap-2 border-b border-slate-800 px-4 py-3">
        <span className="mr-4 text-lg font-bold text-indigo-400">🎟 TicketNest</span>
        <button className={tab("events")} onClick={() => setPage("events")}>Events</button>
        <button className={tab("bookings")} onClick={() => setPage("bookings")}>My Bookings</button>
        {isAdmin && <span className="rounded bg-amber-500/20 px-2 py-0.5 text-xs text-amber-300">admin</span>}
        <button className="ml-auto text-sm text-slate-400 hover:text-white" onClick={logout}>Log out</button>
      </nav>
      <main className="mx-auto max-w-6xl p-4">
        {page === "events" ? <Events isAdmin={isAdmin} /> : <Bookings />}
      </main>
    </div>
  );
}