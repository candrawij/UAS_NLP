"use client";
import { useState, useEffect } from "react";
import {
  adminGetEvaluation,
  type EvaluationData,
  type PerQueryResult,
} from "@/lib/api";
import LoadingSpinner from "@/components/LoadingSpinner";

// ── Helpers ──────────────────────────────────────────────────────────────────

function pct(val: number) {
  return (val * 100).toFixed(1) + "%";
}

function scoreColor(val: number): string {
  if (val >= 0.7) return "text-emerald-600";
  if (val >= 0.4) return "text-amber-500";
  return "text-red-500";
}

function barColor(val: number): string {
  if (val >= 0.7) return "bg-emerald-500";
  if (val >= 0.4) return "bg-amber-400";
  return "bg-red-400";
}

// ── Sub-components ────────────────────────────────────────────────────────────

function MetricCard({
  label,
  k10,
  k20,
  description,
  icon,
}: {
  label: string;
  k10: number;
  k20: number;
  description: string;
  icon: string;
}) {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
      <div className="flex items-start gap-3 mb-4">
        <span className="text-2xl">{icon}</span>
        <div>
          <h3 className="font-semibold text-gray-800 text-sm">{label}</h3>
          <p className="text-xs text-gray-400 mt-0.5">{description}</p>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div className="bg-gray-50 rounded-xl p-3 text-center">
          <p className="text-xs text-gray-400 mb-1">K = 10</p>
          <p className={`text-2xl font-bold ${scoreColor(k10)}`}>{pct(k10)}</p>
        </div>
        <div className="bg-gray-50 rounded-xl p-3 text-center">
          <p className="text-xs text-gray-400 mb-1">K = 20</p>
          <p className={`text-2xl font-bold ${scoreColor(k20)}`}>{pct(k20)}</p>
        </div>
      </div>
    </div>
  );
}

function QueryRow({
  item,
  index,
}: {
  item: PerQueryResult;
  index: number;
}) {
  const [expanded, setExpanded] = useState(false);
  const m10 = item.metrics["K=10"];
  const m20 = item.metrics["K=20"];
  const ndcg10 = m10?.ndcg ?? 0;

  // Which retrieved items are also relevant?
  const relevantSet = new Set(item.relevant.map((r) => r.toLowerCase()));

  return (
    <>
      <tr
        className="border-t border-gray-50 hover:bg-gray-50 transition-colors cursor-pointer"
        onClick={() => setExpanded(!expanded)}
      >
        <td className="px-4 py-3 text-gray-400 text-xs font-mono">{item.query_id}</td>
        <td className="px-4 py-3 text-gray-700 text-sm max-w-xs">
          <div className="flex items-start gap-2">
            <span
              className={`mt-0.5 flex-shrink-0 w-1.5 h-1.5 rounded-full ${barColor(ndcg10)} inline-block`}
            />
            <span className="leading-snug">{item.query}</span>
          </div>
        </td>
        {/* Recall */}
        <td className="px-4 py-3 text-center">
          <span className={`text-sm font-semibold ${scoreColor(m10?.recall ?? 0)}`}>
            {pct(m10?.recall ?? 0)}
          </span>
        </td>
        <td className="px-4 py-3 text-center">
          <span className={`text-sm font-semibold ${scoreColor(m20?.recall ?? 0)}`}>
            {pct(m20?.recall ?? 0)}
          </span>
        </td>
        {/* NDCG */}
        <td className="px-4 py-3 text-center">
          <span className={`text-sm font-semibold ${scoreColor(m10?.ndcg ?? 0)}`}>
            {pct(m10?.ndcg ?? 0)}
          </span>
        </td>
        <td className="px-4 py-3 text-center">
          <span className={`text-sm font-semibold ${scoreColor(m20?.ndcg ?? 0)}`}>
            {pct(m20?.ndcg ?? 0)}
          </span>
        </td>
        {/* HR */}
        <td className="px-4 py-3 text-center">
          <span className={`text-sm font-semibold ${scoreColor(m10?.hr ?? 0)}`}>
            {m10?.hr === 1 ? "✓" : m10?.hr === 0 ? "✗" : pct(m10?.hr ?? 0)}
          </span>
        </td>
        <td className="px-4 py-3 text-center text-gray-400">
          <svg
            className={`w-4 h-4 mx-auto transition-transform ${expanded ? "rotate-180" : ""}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </td>
      </tr>

      {expanded && (
        <tr className="bg-slate-50 border-t border-gray-100">
          <td colSpan={8} className="px-6 py-4">
            <div className="grid grid-cols-2 gap-6">
              {/* Retrieved */}
              <div>
                <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">
                  📋 Hasil Retrieval (Top {item.retrieved.length})
                </p>
                <ol className="space-y-1">
                  {item.retrieved.map((name, i) => {
                    const isHit = relevantSet.has(name.toLowerCase());
                    return (
                      <li key={i} className="flex items-center gap-2 text-xs">
                        <span className="text-gray-400 w-5 text-right flex-shrink-0">
                          {i + 1}.
                        </span>
                        <span
                          className={`px-2 py-0.5 rounded-md ${
                            isHit
                              ? "bg-emerald-100 text-emerald-700 font-medium"
                              : "text-gray-600"
                          }`}
                        >
                          {name}
                        </span>
                        {isHit && (
                          <span className="text-emerald-500 text-xs">✓ relevan</span>
                        )}
                      </li>
                    );
                  })}
                </ol>
              </div>

              {/* Relevant (Ground Truth) */}
              <div>
                <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">
                  🎯 Ground Truth ({item.relevant.length} relevan)
                </p>
                <ul className="space-y-1">
                  {item.relevant.map((name, i) => {
                    const isRetrieved = item.retrieved
                      .map((r) => r.toLowerCase())
                      .includes(name.toLowerCase());
                    return (
                      <li key={i} className="flex items-center gap-2 text-xs">
                        <span
                          className={`px-2 py-0.5 rounded-md ${
                            isRetrieved
                              ? "bg-emerald-100 text-emerald-700 font-medium"
                              : "bg-red-50 text-red-500"
                          }`}
                        >
                          {name}
                        </span>
                        {!isRetrieved && (
                          <span className="text-red-400 text-xs">✗ tidak ditemukan</span>
                        )}
                      </li>
                    );
                  })}
                </ul>
              </div>
            </div>
          </td>
        </tr>
      )}
    </>
  );
}

// ── NDCG Bar Chart ────────────────────────────────────────────────────────────

function NdcgBarChart({ data }: { data: PerQueryResult[] }) {
  const [kValue, setKValue] = useState<"K=10" | "K=20">("K=10");

  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-semibold text-gray-800 text-sm">NDCG per Query</h3>
        <div className="flex gap-1 bg-gray-100 rounded-lg p-1">
          {(["K=10", "K=20"] as const).map((k) => (
            <button
              key={k}
              onClick={() => setKValue(k)}
              className={`px-3 py-1 rounded-md text-xs font-medium transition-colors ${
                kValue === k
                  ? "bg-white shadow text-forest-700"
                  : "text-gray-500 hover:text-gray-700"
              }`}
            >
              {k}
            </button>
          ))}
        </div>
      </div>

      <div className="space-y-2">
        {data.map((item) => {
          const val = item.metrics[kValue]?.ndcg ?? 0;
          return (
            <div key={item.query_id} className="flex items-center gap-3">
              <span className="text-xs font-mono text-gray-400 w-8 flex-shrink-0">
                {item.query_id}
              </span>
              <div className="flex-1 bg-gray-100 rounded-full h-4 overflow-hidden relative">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${barColor(val)}`}
                  style={{ width: `${val * 100}%` }}
                />
                <span
                  className="absolute right-2 top-0 text-xs font-semibold leading-4"
                  style={{ color: val > 0.5 ? "#fff" : "#6b7280" }}
                >
                  {pct(val)}
                </span>
              </div>
              <div className="w-32 text-xs text-gray-500 truncate hidden lg:block" title={item.query}>
                {item.query.slice(0, 30)}…
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

// ── Main Component ─────────────────────────────────────────────────────────────

export default function EvaluasiTab({ password }: { password: string }) {
  const [data, setData] = useState<EvaluationData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    adminGetEvaluation(password)
      .then(setData)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [password]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <LoadingSpinner />
        <span className="ml-3 text-gray-500">Memuat data evaluasi…</span>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-center">
        <p className="text-2xl mb-2">⚠️</p>
        <p className="text-red-700 font-semibold">Gagal memuat data evaluasi</p>
        <p className="text-red-500 text-sm mt-1">{error}</p>
      </div>
    );
  }

  const agg10 = data.aggregate["K=10"];
  const agg20 = data.aggregate["K=20"];

  return (
    <div className="space-y-8">

      {/* Header info */}
      <div className="bg-gradient-to-r from-forest-900 to-forest-700 rounded-2xl p-5 text-white">
        <div className="flex items-center justify-between flex-wrap gap-3">
          <div>
            <h2 className="font-bold text-lg">Hasil Evaluasi Sistem Rekomendasi</h2>
            <p className="text-forest-200 text-sm mt-1">
              Offline evaluation • {data.total_queries} query pengujian
            </p>
          </div>
          <div className="bg-white/10 rounded-xl px-4 py-2 text-xs text-forest-100 font-mono break-all">
            📂 {data.eval_source.split("\\").slice(-3).join(" / ")}
          </div>
        </div>
      </div>

      {/* Aggregate Metric Cards */}
      <div>
        <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">
          Metrik Aggregate (n = {agg10.n_queries} query)
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <MetricCard
            label="Recall@K"
            k10={agg10["Recall@K"]}
            k20={agg20["Recall@K"]}
            description="Proporsi item relevan yang berhasil ditemukan"
            icon="🎯"
          />
          <MetricCard
            label="NDCG@K"
            k10={agg10["NDCG@K"]}
            k20={agg20["NDCG@K"]}
            description="Normalized Discounted Cumulative Gain (urutan relevansi)"
            icon="📊"
          />
          <MetricCard
            label="HR@K"
            k10={agg10["HR@K"]}
            k20={agg20["HR@K"]}
            description="Hit Rate — setidaknya 1 item relevan ditemukan"
            icon="✅"
          />
        </div>
      </div>

      {/* NDCG Bar Chart */}
      <NdcgBarChart data={data.per_query} />

      {/* Per-Query Table */}
      <div>
        <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">
          Detail Per Query — klik baris untuk melihat hasil retrieval
        </h3>
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-100">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase tracking-wide">ID</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase tracking-wide">Query</th>
                  <th className="px-4 py-3 text-center text-xs font-semibold text-gray-400 uppercase tracking-wide" colSpan={2}>Recall</th>
                  <th className="px-4 py-3 text-center text-xs font-semibold text-gray-400 uppercase tracking-wide" colSpan={2}>NDCG</th>
                  <th className="px-4 py-3 text-center text-xs font-semibold text-gray-400 uppercase tracking-wide">HR@10</th>
                  <th className="px-4 py-3 w-8" />
                </tr>
                <tr className="bg-gray-50 border-b border-gray-100">
                  <th />
                  <th />
                  <th className="px-4 py-1 text-center text-xs text-gray-300">@10</th>
                  <th className="px-4 py-1 text-center text-xs text-gray-300">@20</th>
                  <th className="px-4 py-1 text-center text-xs text-gray-300">@10</th>
                  <th className="px-4 py-1 text-center text-xs text-gray-300">@20</th>
                  <th />
                  <th />
                </tr>
              </thead>
              <tbody>
                {data.per_query.map((item, i) => (
                  <QueryRow key={item.query_id} item={item} index={i} />
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Legend */}
      <div className="flex items-center gap-6 text-xs text-gray-400">
        <span className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 inline-block" /> ≥ 70%
        </span>
        <span className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-amber-400 inline-block" /> 40–70%
        </span>
        <span className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-red-400 inline-block" /> &lt; 40%
        </span>
      </div>
    </div>
  );
}
