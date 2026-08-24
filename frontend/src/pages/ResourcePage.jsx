import { useQuery } from "@tanstack/react-query";
import { Search } from "lucide-react";
import { useState } from "react";
import { listResource } from "../api/resources";
import SectionHeader from "../components/SectionHeader";

const configs = {
  products: {
    title: "Products",
    description: "Search the internal chemical/product catalogue.",
    columns: [
      ["name", "Product"], ["sku", "SKU"], ["category_name", "Category"],
      ["cas_number", "CAS"], ["purity", "Purity"], ["unit", "Unit"],
    ],
    searchFields: "name,sku,cas_number,description,applications",
  },
  prices: {
    title: "Price Book",
    description: "Approved prices remain authoritative database facts.",
    columns: [
      ["product_name", "Product"], ["product_sku", "SKU"], ["price", "Price"],
      ["currency", "Currency"], ["unit", "Unit"], ["valid_until", "Valid until"],
    ],
    searchFields: "product__name,product__sku",
  },
  inventory: {
    title: "Inventory",
    description: "Warehouse stock available to authorized users.",
    columns: [
      ["product_name", "Product"], ["warehouse_name", "Warehouse"], ["quantity", "Quantity"],
      ["unit", "Unit"], ["minimum_stock", "Minimum"], ["stock_status", "Status"],
    ],
    searchFields: "product__name,product__sku,warehouse__name",
  },
  customers: {
    title: "Customers",
    description: "Customer profiles and account ownership.",
    columns: [
      ["company_name", "Company"], ["industry", "Industry"], ["city", "City"],
      ["state", "State"], ["status", "Status"], ["assigned_employee_name", "Owner"],
    ],
    searchFields: "company_name,industry,city,state",
  },
};

export default function ResourcePage({ type }) {
  const cfg = configs[type];
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: [type, search],
    queryFn: () => listResource(type, search ? { search } : {}),
  });

  const rows = data?.results || data || [];

  return (
    <div>
      <SectionHeader title={cfg.title} description={cfg.description} />
      <div className="mb-5 flex items-center gap-2 rounded-2xl border border-slate-200 bg-white px-4 py-3 shadow-soft">
        <Search size={18} className="text-slate-400" />
        <input
          className="w-full bg-transparent text-sm outline-none"
          placeholder={`Search ${cfg.title.toLowerCase()}…`}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-soft">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-400">
              <tr>
                {cfg.columns.map(([, label]) => <th key={label} className="px-4 py-3">{label}</th>)}
              </tr>
            </thead>
            <tbody>
              {isLoading ? (
                <tr><td colSpan={cfg.columns.length} className="px-4 py-10 text-center text-slate-400">Loading…</td></tr>
              ) : rows.length === 0 ? (
                <tr><td colSpan={cfg.columns.length} className="px-4 py-10 text-center text-slate-400">No records found.</td></tr>
              ) : rows.map((row) => (
                <tr key={row.id} className="border-t border-slate-100">
                  {cfg.columns.map(([key]) => (
                    <td key={key} className="px-4 py-3">
                      {key === "stock_status" ? (
                        <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs">{row[key]}</span>
                      ) : (
                        row[key] ?? "—"
                      )}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
