import { useQuery } from "@tanstack/react-query";
import { Activity, Boxes, FileText, Sparkles, Users } from "lucide-react";
import { getDashboard } from "../api/dashboard";
import MetricCard from "../components/MetricCard";
import SectionHeader from "../components/SectionHeader";

export default function DashboardPage() {
  const { data, isLoading, error } = useQuery({ queryKey: ["dashboard"], queryFn: getDashboard });

  if (isLoading) return <div className="p-10 text-sm text-slate-500">Loading dashboard…</div>;
  if (error) return <div className="rounded-2xl bg-red-50 p-5 text-sm text-red-700">Could not load dashboard.</div>;

  return (
    <div>
      <SectionHeader
        title="Sales cockpit"
        description="A live operational view of the business data Zenith AI can use as its source of truth."
        action={
          <div className="flex items-center gap-2 rounded-xl bg-slate-950 px-3 py-2 text-xs text-white">
            <Sparkles size={14} /> AI-ready workspace
          </div>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Monthly Sales" value={`₹${Number(data.monthly_sales).toLocaleString("en-IN")}`} hint="Sent quotes" icon={Sparkles} />
        <MetricCard label="Active Customers" value={data.active_customers} hint="Live customer records" icon={Users} />
        <MetricCard label="Open Quotes" value={data.open_quotes} hint="Draft + review" icon={FileText} />
        <MetricCard label="Follow-ups Due" value={data.followups_due} hint="Planned or open" icon={Activity} />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1.3fr_0.7fr]">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-semibold">Top products</h2>
              <p className="text-sm text-slate-500">Most referenced in current quote activity.</p>
            </div>
            <Boxes size={18} className="text-slate-400" />
          </div>
          <div className="mt-5 overflow-x-auto">
            <table className="w-full min-w-[480px] text-left text-sm">
              <thead className="text-xs uppercase tracking-wide text-slate-400">
                <tr>
                  <th className="pb-3">Product</th>
                  <th className="pb-3">SKU</th>
                  <th className="pb-3 text-right">Quote items</th>
                </tr>
              </thead>
              <tbody>
                {data.top_products.map((p) => (
                  <tr key={p.id} className="border-t border-slate-100">
                    <td className="py-3 font-medium">{p.name}</td>
                    <td className="py-3 text-slate-500">{p.sku}</td>
                    <td className="py-3 text-right">{p.quote_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
          <div>
            <h2 className="font-semibold">Recent activity</h2>
            <p className="text-sm text-slate-500">Latest customer interactions.</p>
          </div>
          <div className="mt-4 space-y-3">
            {data.recent_activities.map((item) => (
              <div key={item.id} className="rounded-xl border border-slate-100 p-3">
                <div className="flex items-center justify-between gap-3">
                  <div className="text-sm font-medium">{item.customer__company_name}</div>
                  <div className="text-[11px] text-slate-400">{item.status}</div>
                </div>
                <div className="mt-1 text-xs text-slate-500">{item.activity_type.replace("_", " ")}</div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
