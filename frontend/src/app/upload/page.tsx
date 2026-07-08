"use client";

import { useState } from "react";
import { batchPredictAbsa, type AbsaResponse } from "@/lib/api";

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [results, setResults] = useState<AbsaResponse[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
    }
  };

  const handleProcess = async () => {
    if (!file) {
      setError("Silakan pilih file CSV terlebih dahulu.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const text = await file.text();
      // Asumsi file CSV sederhana: per baris = 1 teks ulasan
      const lines = text.split("\n").filter(line => line.trim().length > 5);
      
      if (lines.length === 0) {
        throw new Error("File CSV kosong atau format tidak valid.");
      }

      // Ambil 50 baris pertama untuk demo agar tidak terlalu lama
      const textsToProcess = lines.slice(0, 50);
      
      const res = await batchPredictAbsa(textsToProcess);
      setResults(res.results);
    } catch (err: any) {
      setError(err.message || "Terjadi kesalahan saat memproses file.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="max-w-4xl mx-auto px-4 py-8 pb-20">
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-heading font-bold text-gray-900 mb-3">
          📁 Upload CSV (Batch Processing)
        </h1>
        <p className="text-gray-500">
          Proses analisis sentimen secara massal dari file ulasan (.csv atau .txt). Maksimal 50 baris untuk demo.
        </p>
      </div>

      <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 mb-8 flex flex-col items-center">
        <label className="w-full max-w-md flex flex-col items-center px-4 py-6 bg-white rounded-xl border-2 border-dashed border-gray-300 cursor-pointer hover:bg-gray-50 hover:border-forest-400 transition-colors">
          <svg className="w-8 h-8 text-gray-400 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
          </svg>
          <span className="text-sm text-gray-600">
            {file ? file.name : "Pilih file CSV / TXT"}
          </span>
          <input type="file" accept=".csv,.txt" className="hidden" onChange={handleFileChange} />
        </label>

        <button
          onClick={handleProcess}
          disabled={loading || !file}
          className="mt-6 w-full max-w-md bg-forest-600 hover:bg-forest-700 disabled:opacity-50 text-white font-semibold py-3 rounded-xl transition-all"
        >
          {loading ? "Memproses Batch..." : "🚀 Proses Data"}
        </button>
        {error && (
          <div className="mt-4 p-3 bg-red-50 text-red-600 rounded-lg text-sm">
            {error}
          </div>
        )}
      </div>

      {results && (
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
          <h3 className="font-bold text-gray-800 text-lg mb-4 border-b pb-2">Hasil Pemrosesan ({results.length} baris)</h3>
          <div className="space-y-4 max-h-[500px] overflow-y-auto pr-2">
            {results.map((res, i) => (
              <div key={i} className="p-4 bg-gray-50 rounded-lg border border-gray-200 text-sm">
                <p className="font-medium text-gray-800 mb-2">"{res.text}"</p>
                {res.results && res.results.length > 0 ? (
                  <div className="flex gap-2 flex-wrap">
                    {res.results.map((r, j) => (
                      <span key={j} className={`px-2 py-0.5 rounded text-xs font-semibold ${r.sentimen === 'positif' ? 'bg-green-100 text-green-700' : r.sentimen === 'negatif' ? 'bg-red-100 text-red-700' : 'bg-gray-200 text-gray-700'}`}>
                        {r.aspek} ({r.sentimen})
                      </span>
                    ))}
                  </div>
                ) : (
                  <span className="text-gray-400 text-xs italic">Tidak ada aspek terdeteksi</span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </main>
  );
}
