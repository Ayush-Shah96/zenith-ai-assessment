import { useState } from "react";
import { Paperclip, Send, Sparkles, Wrench } from "lucide-react";
import api from "../api/client";
import SectionHeader from "../components/SectionHeader";

export default function CopilotPage() {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "I’m Zenith AI. Ask about products, approved pricing, inventory, customers or sales workflows. I’ll distinguish live business facts from knowledge that requires RAG.",
    },
  ]);
  const [loading, setLoading] = useState(false);

  async function send() {
    const value = message.trim();
    if (!value || loading) return;
    setMessages((m) => [...m, { role: "user", text: value }]);
    setMessage("");
    setLoading(true);
    try {
      const { data } = await api.post("/ai/chat/", { message: value });
      setMessages((m) => [...m, {
        role: "assistant",
        text: data.answer || data.detail || "No grounded response was available.",
        meta: data.tool_events || [],
      }]);
    } catch (err) {
      setMessages((m) => [...m, {
        role: "assistant",
        text: err?.response?.data?.detail || "The AI service is currently unavailable.",
      }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <SectionHeader
        title="AI Copilot"
        description="One orchestration layer for text, tools, RAG, image analysis and future voice workflows."
      />

      <div className="grid gap-6 xl:grid-cols-[1fr_320px]">
        <section className="flex min-h-[640px] flex-col rounded-2xl border border-slate-200 bg-white shadow-soft">
          <div className="flex items-center gap-3 border-b border-slate-100 p-4">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-slate-950 text-white"><Sparkles size={18} /></div>
            <div>
              <div className="font-medium">Zenith AI</div>
              <div className="text-xs text-slate-400">Grounded sales copilot</div>
            </div>
          </div>

          <div className="flex-1 space-y-4 overflow-y-auto p-4 md:p-6">
            {messages.map((item, idx) => (
              <div key={idx} className={`flex ${item.role === "user" ? "justify-end" : "justify-start"}`}>
                <div className={`max-w-2xl rounded-2xl px-4 py-3 text-sm leading-6 ${
                  item.role === "user" ? "bg-slate-950 text-white" : "bg-slate-50 text-slate-700"
                }`}>
                  {item.text}
                  {item.meta?.length ? (
                    <div className="mt-3 space-y-1 border-t border-slate-200 pt-2 text-xs text-slate-500">
                      {item.meta.map((e, i) => <div key={i} className="flex items-center gap-2"><Wrench size={12} />{e.name}: {e.status}</div>)}
                    </div>
                  ) : null}
                </div>
              </div>
            ))}
            {loading && <div className="text-sm text-slate-400">Thinking…</div>}
          </div>

          <div className="border-t border-slate-100 p-4">
            <div className="flex items-end gap-2 rounded-2xl border border-slate-200 bg-slate-50 p-2">
              <button className="rounded-xl p-2 text-slate-500 hover:bg-white"><Paperclip size={18} /></button>
              <textarea
                rows={2}
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    send();
                  }
                }}
                className="max-h-40 flex-1 resize-none bg-transparent px-2 py-2 text-sm outline-none"
                placeholder="Ask about a product, price, inventory or customer…"
              />
              <button
                onClick={send}
                disabled={loading}
                className="grid h-10 w-10 place-items-center rounded-xl bg-slate-950 text-white disabled:opacity-40"
              >
                <Send size={17} />
              </button>
            </div>
            <div className="mt-2 text-[11px] text-slate-400">
              AI does not invent authoritative business facts. Cloud AI must be configured for live responses.
            </div>
          </div>
        </section>

        <aside className="space-y-4">
          {[
            ["Current price", "Check an approved price and validity window."],
            ["Inventory check", "See warehouse stock from business data."],
            ["Compare products", "Bring product specifications together."],
            ["Analyze RFQ", "Extract requirements and route to matching."],
          ].map(([title, text]) => (
            <button
              key={title}
              onClick={() => setMessage(title === "Current price" ? "What is the current approved price for Acetone?" : text)}
              className="w-full rounded-2xl border border-slate-200 bg-white p-4 text-left shadow-soft hover:border-slate-300"
            >
              <div className="font-medium">{title}</div>
              <div className="mt-1 text-sm leading-5 text-slate-500">{text}</div>
            </button>
          ))}
        </aside>
      </div>
    </div>
  );
}
