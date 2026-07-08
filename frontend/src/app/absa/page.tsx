"use client";

import { useState } from "react";
import { predictAbsa, type AbsaResponse } from "@/lib/api";

export default function AbsaPage() {
  const [text, setText] = useState(
    "Tempat camping ini pemandangannya sangat indah dan bersih, tapi sayang toiletnya kotor dan akses jalan ke lokasi rusak parah."
  );
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AbsaResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handlePredict = async () => {
    if (!text.trim()) {
      setError("Silakan masukkan teks ulasan.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await predictAbsa(text);
      setResult(res);
    } catch (err: any) {
      setError(err.message || "Terjadi kesalahan.");
    } finally {
      setLoading(false);
    }
  };

  const getAspectIcon = (aspek: string) => {
    switch (aspek) {
      case "pemandangan": return "🌄";
      case "kebersihan": return "🧹";
      case "akses jalan": return "🛣️";
      case "fasilitas": return "🚽";
      case "harga": return "💵";
      case "suasana": return "🍃";
      case "keamanan": return "🛡️";
      case "owner ramah": return "🤝";
      default: return "🏕️";
    }
  };

  const highlightText = (text: string, results: AbsaResponse["results"]) => {
    if (!results) return text;
    let highlighted = text;
    
    // Kumpulkan semua keywords
    const kws = new Set<string>();
    results.forEach(r => r.kata_kunci.forEach(k => kws.add(k)));
    
    // Sort berdasar panjang kata kunci (terpanjang duluan) agar tidak tertimpa
    const sortedKws = Array.from(kws).sort((a, b) => b.length - a.length);
    
    const negKws = ["kotor", "rusak", "buruk", "jelek", "parah", "jorok", "kumuh", "mahal", "sulit", "berbahaya", "bahaya", "licin", "banjir"];

    sortedKws.forEach((kw) => {
      const isNeg = negKws.includes(kw);
      const spanClass = isNeg 
        ? "bg-red-100 text-red-700 border border-red-200 px-1 rounded font-semibold mx-0.5" 
        : "bg-amber-100 text-amber-700 border border-amber-200 px-1 rounded font-semibold mx-0.5";
      
      const regex = new RegExp(`(${kw})`, "gi");
      highlighted = highlighted.replace(regex, `<span class="${spanClass}">$1</span>`);
    });

    return <div dangerouslySetInnerHTML={{ __html: highlighted }} />;
  };

  return (
    <main className="max-w-5xl mx-auto px-4 py-8 pb-20">
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-heading font-bold text-gray-900 mb-3">
          📊 Uji Sentimen Ulasan (ABSA)
        </h1>
        <p className="text-gray-500 max-w-2xl mx-auto">
          Model supervised learning <strong>Logistic Regression + TF-IDF</strong> dapat memprediksi sentimen untuk aspek-aspek yang disebutkan dalam ulasan di bawah ini.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-5 gap-8">
        {/* Left Col: Input & Highlights */}
        <div className="md:col-span-3 space-y-6">
          <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              ✍️ Tulis atau paste ulasan tempat kemah:
            </label>
            <textarea
              className="w-full h-32 p-4 rounded-xl border-2 border-gray-100 bg-gray-50 focus:border-forest-500 focus:ring-0 transition-colors resize-none mb-4"
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Contoh: Tempatnya indah tapi sayang toiletnya kotor..."
            />
            <button
              onClick={handlePredict}
              disabled={loading}
              className="w-full bg-forest-600 hover:bg-forest-700 disabled:opacity-50 text-white font-semibold py-3 rounded-xl transition-all"
            >
              {loading ? "Menganalisis..." : "🔬 Analisis Aspek & Sentimen"}
            </button>
            {error && (
              <div className="mt-4 p-3 bg-red-50 text-red-600 rounded-lg text-sm">
                {error}
              </div>
            )}
          </div>

          {result && (
            <div className="bg-slate-900 p-6 rounded-2xl shadow-sm">
              <div className="flex gap-4 mb-4 text-xs text-slate-400">
                <div className="flex items-center gap-1">
                  <span className="w-2.5 h-2.5 rounded-full bg-amber-400"></span> Kata kunci terdeteksi
                </div>
                <div className="flex items-center gap-1">
                  <span className="w-2.5 h-2.5 rounded-full bg-red-500"></span> Kata kunci negatif
                </div>
              </div>
              <div className="text-slate-100 leading-relaxed italic text-lg border-l-4 border-forest-500 pl-4 py-2">
                {highlightText(result.text, result.results)}
              </div>
            </div>
          )}
        </div>

        {/* Right Col: Results */}
        <div className="md:col-span-2 space-y-6">
          {!result && (
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 h-full">
              <h3 className="font-semibold text-gray-700 mb-4">💡 Aspek yang dikenali:</h3>
              <div className="grid grid-cols-2 gap-y-4 text-sm text-gray-600">
                <div className="flex items-center gap-2"><span>🌄</span> Pemandangan</div>
                <div className="flex items-center gap-2"><span>🧹</span> Kebersihan</div>
                <div className="flex items-center gap-2"><span>🛣️</span> Akses Jalan</div>
                <div className="flex items-center gap-2"><span>🚽</span> Fasilitas</div>
                <div className="flex items-center gap-2"><span>💵</span> Harga</div>
                <div className="flex items-center gap-2"><span>🍃</span> Suasana</div>
                <div className="flex items-center gap-2"><span>🛡️</span> Keamanan</div>
                <div className="flex items-center gap-2"><span>🤝</span> Owner Ramah</div>
              </div>
            </div>
          )}

          {result && (
            <div className="space-y-4">
              <h3 className="font-bold text-gray-800 text-lg">🎯 Hasil per Aspek:</h3>
              {result.results.map((res, i) => {
                const isPos = res.sentimen === "positif";
                const isNeg = res.sentimen === "negatif";
                const bgColor = isPos ? "bg-forest-50 border-forest-200" : isNeg ? "bg-red-50 border-red-200" : "bg-gray-50 border-gray-200";
                const textColor = isPos ? "text-forest-600" : isNeg ? "text-red-500" : "text-gray-500";
                const barColor = isPos ? "bg-forest-500" : isNeg ? "bg-red-500" : "bg-gray-400";
                const icon = isPos ? "🟢" : isNeg ? "🔴" : "⚪";
                const w = isPos ? "w-full" : isNeg ? "w-0" : "w-1/2";

                return (
                  <div key={i} className={`p-4 rounded-xl border ${bgColor} shadow-sm`}>
                    <div className="flex justify-between items-center mb-3">
                      <div>
                        <div className="font-bold text-gray-800 capitalize flex items-center gap-2">
                          {getAspectIcon(res.aspek)} {res.aspek}
                        </div>
                        <div className="text-xs text-gray-500 mt-1">
                          Kunci: {res.kata_kunci.length ? res.kata_kunci.map(k=><code key={k} className="bg-white/50 px-1 rounded mx-0.5">{k}</code>) : "—"}
                        </div>
                      </div>
                      <div className={`font-bold text-lg flex items-center gap-1.5 ${textColor}`}>
                        {icon} <span className="uppercase text-sm">{res.sentimen}</span>
                      </div>
                    </div>
                    <div className="h-1.5 w-full bg-white rounded-full overflow-hidden">
                      <div className={`h-full ${barColor} ${w} rounded-full`}></div>
                    </div>
                  </div>
                );
              })}

              <div className="mt-8 bg-slate-900 p-6 rounded-2xl text-center shadow-lg border border-slate-700 relative overflow-hidden">
                <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-forest-500 to-amber-500"></div>
                <h3 className="font-bold text-white text-sm mb-4 uppercase tracking-wider text-slate-300">Skor Keseluruhan</h3>
                <div className={`text-5xl font-black mb-2 ${result.summary.kesan === 'Positif' ? 'text-forest-400' : result.summary.kesan === 'Negatif' ? 'text-red-400' : 'text-amber-400'}`}>
                  {result.summary.skor_bersih > 0 ? "+" : ""}{result.summary.skor_bersih}%
                </div>
                <div className="text-slate-400 text-sm font-medium">
                  Kesan: <span className="text-white">{result.summary.kesan}</span> ({result.summary.total_aspek} Aspek)
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
