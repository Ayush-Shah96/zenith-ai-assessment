import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Sparkles } from "lucide-react";
import { login } from "../api/auth";

export default function LoginPage() {
  const [username, setUsername] = useState("sales@zenith.local");
  const [password, setPassword] = useState("Sales123!");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  async function onSubmit(e) {
    e.preventDefault();
    setError("");
    try {
      await login(username, password);
      navigate("/");
    } catch (err) {
      setError(err?.response?.data?.detail || "Could not sign in.");
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 px-4">
      <div className="mx-auto flex min-h-screen max-w-6xl items-center justify-center py-10">
        <div className="grid w-full overflow-hidden rounded-3xl bg-white shadow-2xl lg:grid-cols-[1.1fr_0.9fr]">
          <div className="hidden bg-slate-950 p-12 text-white lg:block">
            <div className="flex items-center gap-3">
              <div className="grid h-10 w-10 place-items-center rounded-xl bg-white text-slate-950">
                <Sparkles size={18} />
              </div>
              <div>
                <div className="font-semibold">Zenith AI</div>
                <div className="text-xs text-slate-400">Sales Intelligence</div>
              </div>
            </div>
            <div className="mt-20 max-w-md">
              <div className="text-sm uppercase tracking-[0.2em] text-slate-500">AI-native workspace</div>
              <h1 className="mt-4 text-4xl font-semibold tracking-tight">
                Your sales team, grounded in the right data.
              </h1>
              <p className="mt-5 text-sm leading-6 text-slate-400">
                Products, pricing, inventory, customers and AI workflows in one operational surface.
              </p>
            </div>
          </div>

          <form onSubmit={onSubmit} className="p-8 md:p-12">
            <div className="lg:hidden">
              <div className="mb-10 flex items-center gap-3">
                <div className="grid h-10 w-10 place-items-center rounded-xl bg-slate-950 text-white">
                  <Sparkles size={18} />
                </div>
                <div>
                  <div className="font-semibold">Zenith AI</div>
                  <div className="text-xs text-slate-400">Sales Intelligence</div>
                </div>
              </div>
            </div>

            <div className="max-w-sm">
              <div className="text-sm text-slate-400">Welcome back</div>
              <h2 className="mt-1 text-2xl font-semibold tracking-tight">Sign in</h2>
              <p className="mt-2 text-sm text-slate-500">
                Use the seeded demo account to explore the MVP.
              </p>

              <label className="mt-8 block text-sm font-medium">Username</label>
              <input
                className="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 outline-none focus:border-slate-400"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
              />

              <label className="mt-4 block text-sm font-medium">Password</label>
              <input
                type="password"
                className="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 outline-none focus:border-slate-400"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />

              {error && <div className="mt-4 rounded-xl bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>}

              <button className="mt-6 w-full rounded-xl bg-slate-950 px-4 py-3 font-medium text-white hover:bg-slate-800">
                Enter Zenith AI
              </button>

              <div className="mt-6 rounded-xl bg-slate-50 p-4 text-xs text-slate-500">
                Sales: sales@zenith.local / Sales123!
              </div>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
