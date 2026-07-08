"use client";

import { useState, useEffect } from "react";
import { getDashboardMetrics } from "@/lib/api";

export default function DashboardPage() {
  const [metrics, setMetrics] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getDashboardMetrics()
      .then(setMetrics)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-center py-20">Loading dashboard...</div>;
  if (error) return <div className="text-center py-20 text-red-500">Error: {error}</div>;

  const absa = metrics?.absa || {};
  const ner = metrics?.ner || {};

  return (
    <main className="max-w-6xl mx-auto px-4 py-8 pb-20 space-y-8">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-heading font-bold text-gray-900 mb-2">📊 Dashboard Evaluasi Model</h1>
        <p className="text-gray-500">Hasil pengujian performa Machine Learning</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* ABSA Metrics */}
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
          <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
            <span>🎭</span> ABSA (Naive Bayes)
          </h2>
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div className="bg-forest-50 p-4 rounded-xl border border-forest-100">
              <div className="text-sm text-forest-600 mb-1">Akurasi Keseluruhan</div>
              <div className="text-3xl font-black text-forest-800">
                {(absa.accuracy * 100).toFixed(1)}%
              </div>
            </div>
            <div className="bg-amber-50 p-4 rounded-xl border border-amber-100">
              <div className="text-sm text-amber-700 mb-1">Macro F1-Score</div>
              <div className="text-3xl font-black text-amber-900">
                {(absa.macro_f1 * 100).toFixed(1)}%
              </div>
            </div>
          </div>
          
          <h3 className="text-sm font-bold text-gray-700 mb-2">Laporan Klasifikasi:</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left text-gray-600">
              <thead className="text-xs text-gray-700 uppercase bg-gray-50">
                <tr>
                  <th className="px-4 py-2 rounded-tl-lg">Kelas</th>
                  <th className="px-4 py-2">Precision</th>
                  <th className="px-4 py-2">Recall</th>
                  <th className="px-4 py-2">F1-Score</th>
                  <th className="px-4 py-2 rounded-tr-lg">Support</th>
                </tr>
              </thead>
              <tbody>
                {absa.classification_report && Object.entries(absa.classification_report)
                  .filter(([k]) => !['accuracy', 'macro avg', 'weighted avg'].includes(k))
                  .map(([cls, scores]: any) => (
                  <tr key={cls} className="border-b">
                    <td className="px-4 py-2 font-medium capitalize">{cls}</td>
                    <td className="px-4 py-2">{scores.precision.toFixed(2)}</td>
                    <td className="px-4 py-2">{scores.recall.toFixed(2)}</td>
                    <td className="px-4 py-2">{scores['f1-score'].toFixed(2)}</td>
                    <td className="px-4 py-2">{scores.support}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* NER Metrics */}
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
          <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
            <span>🏷️</span> NER (Rule-Based Regex)
          </h2>
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div className="bg-blue-50 p-4 rounded-xl border border-blue-100">
              <div className="text-sm text-blue-600 mb-1">Token Accuracy</div>
              <div className="text-3xl font-black text-blue-800">
                {(ner.token_accuracy * 100).toFixed(1)}%
              </div>
            </div>
            <div className="bg-purple-50 p-4 rounded-xl border border-purple-100">
              <div className="text-sm text-purple-700 mb-1">Macro F1-Score</div>
              <div className="text-3xl font-black text-purple-900">
                {(ner.macro_f1 * 100).toFixed(1)}%
              </div>
            </div>
          </div>

          <h3 className="text-sm font-bold text-gray-700 mb-2">Performa per Entitas (F1-Score):</h3>
          <div className="space-y-3">
            {ner.per_label && Object.entries(ner.per_label).map(([label, scores]: any) => {
              const f1 = scores.f1 * 100;
              return (
                <div key={label}>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="font-semibold text-gray-700">{label}</span>
                    <span className="text-gray-500">{f1.toFixed(1)}% (n={scores.support})</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div className="bg-blue-600 h-2 rounded-full" style={{ width: `${f1}%` }}></div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </main>
  );
}
