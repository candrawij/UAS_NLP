"use client";

import { useState } from "react";
import { predictNer, type NerResponse } from "@/lib/api";

export default function NerPage() {
  const [text, setText] = useState(
    "Camping di Gunung Merbabu via Selo sangat menyenangkan, tiket masuk Rp 25.000 per orang. Toiletnya bersih."
  );
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<NerResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handlePredict = async () => {
    if (!text.trim()) {
      setError("Silakan masukkan teks ulasan.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await predictNer(text);
      setResult(res);
    } catch (err: any) {
      setError(err.message || "Terjadi kesalahan.");
    } finally {
      setLoading(false);
    }
  };

  const getColorByLabel = (label: string) => {
    switch (label) {
      case "LOC": return "bg-blue-100 text-blue-800 border-blue-200";
      case "ORG": return "bg-purple-100 text-purple-800 border-purple-200";
      case "PROD": return "bg-amber-100 text-amber-800 border-amber-200";
      case "PRICE": return "bg-green-100 text-green-800 border-green-200";
      case "TIME": return "bg-orange-100 text-orange-800 border-orange-200";
      case "ASPECT": return "bg-pink-100 text-pink-800 border-pink-200";
      default: return "bg-gray-100 text-gray-800 border-gray-200";
    }
  };

  const renderHighlightedText = (res: NerResponse) => {
    if (!res.entities || res.entities.length === 0) return res.text;

    const elements = [];
    let lastEnd = 0;

    res.entities.forEach((ent, i) => {
      // Teks sebelum entitas
      if (ent.start > lastEnd) {
        elements.push(<span key={`text-${i}`}>{res.text.slice(lastEnd, ent.start)}</span>);
      }

      // Entitas
      elements.push(
        <span
          key={`ent-${i}`}
          className={`px-1.5 py-0.5 mx-0.5 rounded border ${getColorByLabel(ent.label)} text-sm font-semibold`}
          title={`Label: ${ent.label}`}
        >
          {res.text.slice(ent.start, ent.end)}
          <span className="text-[0.6rem] ml-1 uppercase opacity-70">[{ent.label}]</span>
        </span>
      );
      lastEnd = ent.end;
    });

    // Sisa teks
    if (lastEnd < res.text.length) {
      elements.push(<span key="text-last">{res.text.slice(lastEnd)}</span>);
    }

    return <div className="leading-8 text-gray-700">{elements}</div>;
  };

  return (
    <main className="max-w-4xl mx-auto px-4 py-8 pb-20">
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-heading font-bold text-gray-900 mb-3">
          🔍 Named Entity Recognition (NER)
        </h1>
        <p className="text-gray-500">
          Ekstraksi informasi penting (Lokasi, Harga, Aspek, dll) dari teks ulasan kemah.
        </p>
      </div>

      <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 mb-8">
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          Teks Ulasan:
        </label>
        <textarea
          className="w-full h-32 p-4 rounded-xl border-2 border-gray-100 bg-gray-50 focus:border-forest-500 focus:ring-0 transition-colors resize-none mb-4"
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <button
          onClick={handlePredict}
          disabled={loading}
          className="w-full bg-forest-600 hover:bg-forest-700 disabled:opacity-50 text-white font-semibold py-3 rounded-xl transition-all"
        >
          {loading ? "Mengekstrak..." : "⚡ Ekstrak Entitas"}
        </button>
        {error && (
          <div className="mt-4 p-3 bg-red-50 text-red-600 rounded-lg text-sm">
            {error}
          </div>
        )}
      </div>

      {result && (
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
          <h3 className="font-bold text-gray-800 text-lg mb-4 border-b pb-2">Hasil Ekstraksi</h3>
          {renderHighlightedText(result)}
          
          <div className="mt-6 pt-4 border-t flex flex-wrap gap-2 text-xs">
            <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded">LOC = Lokasi</span>
            <span className="px-2 py-1 bg-green-100 text-green-800 rounded">PRICE = Harga</span>
            <span className="px-2 py-1 bg-pink-100 text-pink-800 rounded">ASPECT = Aspek Penilaian</span>
            <span className="px-2 py-1 bg-amber-100 text-amber-800 rounded">PROD = Produk/Alat</span>
            <span className="px-2 py-1 bg-orange-100 text-orange-800 rounded">TIME = Waktu</span>
            <span className="px-2 py-1 bg-purple-100 text-purple-800 rounded">ORG = Organisasi</span>
          </div>
        </div>
      )}
    </main>
  );
}
