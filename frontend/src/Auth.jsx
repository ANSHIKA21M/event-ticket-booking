import { useState } from "react";
import { api } from "./api";

export default function Auth({ onLogin }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      if (mode === "register") await api("/api/auth/register", { method: "POST", body: form });
      const { access_token } = await api("/api/auth/login", { method: "POST", body: form });
      onLogin(access_token);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const input = "w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 outline-none focus:border-indigo-400";
  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-slate-950 to-indigo-950 p-4">
      <form onSubmit={submit} className="w-full max-w-sm space-y-4 rounded-2xl bg-slate-900/80 p-6 text-slate-100 shadow-xl">
        <h1 className="text-2xl font-bold">{mode === "login" ? "Welcome back" : "Create account"}</h1>
        <input className={input} type="email" placeholder="Email" required value={form.email}
          onChange={(e) => setForm({ ...form, email: e.target.value })} />
        <input className={input} type="password" placeholder="Password (min 8 chars)" required value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })} />
        {error && <p className="text-sm text-red-400">{error}</p>}
        <button disabled={busy} className="w-full rounded-lg bg-indigo-500 py-2 font-semibold hover:bg-indigo-400 disabled:opacity-50">
          {busy ? "Please wait..." : mode === "login" ? "Log in" : "Register"}
        </button>
        <button type="button" className="w-full text-sm text-slate-400 hover:text-white"
          onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}>
          {mode === "login" ? "No account? Register" : "Have an account? Log in"}
        </button>
      </form>
    </div>
  );
}