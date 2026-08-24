import SectionHeader from "../components/SectionHeader";

const copy = {
  quotes: ["Quotes", "Draft → Human Review → Manager Approval → Finalize."],
  activities: ["Sales Activities", "Track calls, meetings, notes and follow-ups."],
  knowledge: ["Knowledge Center", "Admin workspace for documents, versions and publishing status."],
  analytics: ["Analytics", "Management dashboards for sales, quote pipeline and product demand."],
  employees: ["Employees", "Role-aware employee management and transparent sales metrics."],
  settings: ["Settings", "Workspace configuration and integration health."],
};

export default function PlaceholderPage({ type }) {
  const [title, description] = copy[type] || ["Workspace", "Zenith AI module."];
  return (
    <div>
      <SectionHeader title={title} description={description} />
      <div className="grid place-items-center rounded-2xl border border-dashed border-slate-300 bg-white p-20 text-center shadow-soft">
        <div className="max-w-md">
          <div className="text-sm uppercase tracking-[0.18em] text-slate-400">Phase 1 shell</div>
          <h2 className="mt-3 text-2xl font-semibold">Module boundary is ready.</h2>
          <p className="mt-2 text-sm leading-6 text-slate-500">
            The backend contract and navigation surface are established so this workflow can be expanded without changing the application architecture.
          </p>
        </div>
      </div>
    </div>
  );
}
