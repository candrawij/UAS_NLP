"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import SearchHistory from "@/components/SearchHistory";
import { addToHistory } from "@/lib/history";
import type { Metadata } from "next";

const CONTOH_QUERY = [
  "tempat kemah sejuk dengan pemandangan gunung",
  "camping murah dekat Jogja untuk keluarga",
  "kemah yang sepi dan tenang",
  "camping ground dengan fasilitas toilet bersih",
  "kemah akses jalan bagus untuk mobil",
];

const HERO_STATS = [
  { value: "54+", label: "Tempat Kemah" },
  { value: "AI", label: "Rekomendasi Cerdas" },
  { value: "<3s", label: "Waktu Respons" },
];

export default function HomePage() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const q = query.trim();
    if (!q || q.length < 3) return;
    setLoading(true);
    addToHistory(q);
    router.push(`/results?q=${encodeURIComponent(q)}`);
  };

  const handleExampleClick = (q: string) => {
    setQuery(q);
  };

  return (
    <main className="min-h-screen">
      {/* ── Hero Section ────────────────────────────────────────────────────── */}
      <section className="relative min-h-[90vh] flex items-center justify-center overflow-hidden">
        {/* Background image */}
        <div
          className="absolute inset-0 bg-cover bg-center"
          style={{
            backgroundImage: `url("https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?w=1600&auto=format&fit=crop&q=80")`,
          }}
        />
        {/* Gradient overlay */}
        <div className="absolute inset-0 hero-overlay" />

        {/* Content */}
        <div className="relative z-10 w-full max-w-3xl mx-auto px-4 text-center py-16">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 bg-white/15 backdrop-blur-sm border border-white/25 text-white text-xs font-medium px-4 py-1.5 rounded-full mb-6">
            <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse" />
            Didukung Kecerdasan Buatan · Jawa Tengah & DIY
          </div>

          {/* Headline */}
          <h1 className="font-heading font-bold text-white text-4xl sm:text-5xl lg:text-6xl leading-tight mb-4">
            Temukan Tempat Kemah
            <br />
            <span className="text-green-300">Impian Anda</span>
          </h1>
          <p className="text-white/80 text-base sm:text-lg mb-10 max-w-xl mx-auto">
            Ceritakan preferensi Anda dalam bahasa natural — sistem AI kami
            akan mencarikan tempat kemah yang paling sesuai dari 54 lokasi terkurasi.
          </p>

          {/* Search form */}
          <form onSubmit={handleSearch} className="mb-5">
            <div className="flex flex-col sm:flex-row gap-3 bg-white/10 backdrop-blur-md p-2 rounded-2xl border border-white/20">
              <div className="relative flex-1">
                <svg
                  className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400"
                  fill="none" stroke="currentColor" viewBox="0 0 24 24"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                    d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <input
                  type="text"
                  id="hero-search"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Deskripsikan tempat kemah impian Anda..."
                  className="
                    w-full bg-white rounded-xl py-4 pl-12 pr-4
                    text-gray-800 placeholder:text-gray-400
                    focus:outline-none focus:ring-2 focus:ring-forest-500
                    text-base transition-shadow
                  "
                />
              </div>
              <button
                type="submit"
                id="hero-search-btn"
                disabled={loading || query.trim().length < 3}
                className="
                  px-8 py-4 bg-forest-700 text-white font-semibold rounded-xl
                  hover:bg-forest-900 disabled:opacity-50 disabled:cursor-not-allowed
                  transition-all duration-200 active:scale-95 flex-shrink-0
                  flex items-center justify-center gap-2
                "
              >
                {loading ? (
                  <>
                    <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"/>
                    </svg>
                    Mencari...
                  </>
                ) : (
                  "Cari Tempat"
                )}
              </button>
            </div>
          </form>

          {/* Example queries */}
          <div className="flex flex-wrap justify-center gap-2">
            <span className="text-white/60 text-sm self-center">Coba:</span>
            {CONTOH_QUERY.map((q) => (
              <button
                key={q}
                onClick={() => handleExampleClick(q)}
                className="
                  px-3 py-1.5 bg-white/15 backdrop-blur-sm border border-white/25
                  text-white/90 text-xs rounded-full
                  hover:bg-white/25 transition-all duration-150
                "
              >
                {q}
              </button>
            ))}
          </div>
        </div>

        {/* Stats */}
        <div className="absolute bottom-0 left-0 right-0 z-10">
          <div className="max-w-3xl mx-auto px-4 pb-8 flex justify-center gap-8 sm:gap-16">
            {HERO_STATS.map((s) => (
              <div key={s.label} className="text-center">
                <p className="font-heading font-bold text-white text-2xl sm:text-3xl">{s.value}</p>
                <p className="text-white/60 text-xs mt-0.5">{s.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Search History Section ────────────────────────────────────────── */}
      <section className="max-w-3xl mx-auto px-4 py-8">
        <SearchHistory />
      </section>

      {/* ── CTA Catalog Section ──────────────────────────────────────────── */}
      <section className="bg-forest-50 border-t border-forest-100 py-12">
        <div className="max-w-3xl mx-auto px-4 text-center">
          <h2 className="font-heading font-semibold text-forest-900 text-2xl mb-2">
            Jelajahi Semua Tempat Kemah
          </h2>
          <p className="text-gray-500 text-sm mb-6">
            Lihat katalog lengkap 54 tempat kemah, filter berdasarkan lokasi dan rating.
          </p>
          <a
            href="/catalog"
            className="
              inline-flex items-center gap-2 px-6 py-3 rounded-xl
              bg-forest-700 text-white font-semibold text-sm
              hover:bg-forest-900 transition-colors shadow-sm
            "
          >
            Lihat Katalog Lengkap
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7"/>
            </svg>
          </a>
        </div>
      </section>

      {/* ── How it works ─────────────────────────────────────────────────── */}
      <section className="py-16 max-w-4xl mx-auto px-4">
        <h2 className="font-heading font-semibold text-gray-800 text-2xl text-center mb-12">
          Cara Kerja
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-8">
          {[
            {
              icon: "✍️",
              title: "Deskripsikan Preferensi",
              desc: "Ketik apa yang Anda inginkan: suasana, fasilitas, harga, lokasi.",
            },
            {
              icon: "🤖",
              title: "AI Mencari",
              desc: "Sistem kami menganalisis ribuan ulasan Google Maps untuk menemukan tempat yang paling cocok.",
            },
            {
              icon: "🏕️",
              title: "Temukan & Kunjungi",
              desc: "Baca profil tempat, cek fasilitas & harga, lalu hubungi pemilik via WhatsApp.",
            },
          ].map((step) => (
            <div key={step.title} className="text-center">
              <div className="text-4xl mb-4">{step.icon}</div>
              <h3 className="font-heading font-semibold text-gray-800 mb-2">{step.title}</h3>
              <p className="text-gray-500 text-sm leading-relaxed">{step.desc}</p>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
