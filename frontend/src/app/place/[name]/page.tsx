"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { getPlaceDetail, type PlaceDetail } from "@/lib/api";
import AspectBar from "@/components/AspectBar";
import CTAButtons from "@/components/CTAButtons";
import LoadingSpinner from "@/components/LoadingSpinner";

const PLACEHOLDER =
  "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='800' height='400' viewBox='0 0 800 400'%3E%3Crect width='800' height='400' fill='%23e8f5e9'/%3E%3Ctext x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' font-size='80'%3E🏕️%3C/text%3E%3C/svg%3E";

export default function PlaceDetailPage() {
  const params = useParams();
  const router = useRouter();
  const name   = decodeURIComponent(params.name as string);

  const [place, setPlace]     = useState<PlaceDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [imgError, setImgError] = useState(false);

  useEffect(() => {
    getPlaceDetail(name)
      .then(setPlace)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [name]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" text="Memuat detail tempat..." />
      </div>
    );
  }

  if (!place) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-4 text-center px-4">
        <p className="text-5xl">😕</p>
        <h1 className="font-heading font-bold text-gray-800 text-xl">Tempat Tidak Ditemukan</h1>
        <p className="text-gray-400 text-sm max-w-xs">
          Tempat yang Anda cari mungkin telah dihapus atau nama tidak sesuai.
        </p>
        <button
          onClick={() => router.back()}
          className="px-5 py-2.5 bg-forest-700 text-white rounded-xl text-sm font-medium hover:bg-forest-900 transition-colors"
        >
          Kembali
        </button>
      </div>
    );
  }

  const sortedAspek = Object.entries(place.aspek_profil)
    .sort(([, a], [, b]) => b.skor - a.skor);

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="max-w-3xl mx-auto px-4 py-8">

        {/* Back button */}
        <button
          onClick={() => router.back()}
          className="flex items-center gap-1.5 text-forest-700 hover:text-forest-900 text-sm mb-6 transition-colors"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7"/>
          </svg>
          Kembali ke hasil
        </button>

        {/* Hero Photo */}
        <div className="relative w-full h-56 sm:h-72 rounded-2xl overflow-hidden mb-6 bg-forest-100">
          <img
            src={imgError || !place.photo_url ? PLACEHOLDER : place.photo_url}
            alt={place.nama_tempat}
            onError={() => setImgError(true)}
            className="w-full h-full object-cover"
          />
          {/* Rating overlay */}
          <div className="absolute bottom-3 right-3 bg-white/90 backdrop-blur-sm rounded-xl px-3 py-1.5 flex items-center gap-1.5 shadow-sm">
            <span className="text-amber-500 text-sm">★</span>
            <span className="font-semibold text-gray-800 text-sm">{place.rating_rata2.toFixed(1)}</span>
            <span className="text-gray-400 text-xs">({place.jumlah_ulasan})</span>
          </div>
        </div>

        {/* Header */}
        <div className="mb-6">
          <h1 className="font-heading font-bold text-gray-900 text-2xl sm:text-3xl mb-1">
            {place.nama_tempat}
          </h1>
          <p className="text-gray-400 flex items-center gap-1.5 text-sm">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            {place.lokasi}
          </p>
        </div>

        {/* CTA Buttons */}
        <div className="mb-8">
          <CTAButtons
            gmaps_link={place.gmaps_link}
            whatsapp={place.whatsapp}
            website={place.website}
            nama_tempat={place.nama_tempat}
          />
        </div>

        {/* ── Profil Aspek ─────────────────────────────────────────────── */}
        {sortedAspek.length > 0 && (
          <section className="bg-white rounded-2xl border border-gray-100 p-5 mb-4 shadow-sm">
            <h2 className="font-heading font-semibold text-gray-700 text-base mb-4 flex items-center gap-2">
              <span>📊</span> Profil Aspek
            </h2>
            <div className="space-y-3">
              {sortedAspek.map(([aspek, data]) => (
                <AspectBar key={aspek} aspek={aspek} data={data} />
              ))}
            </div>
          </section>
        )}

        {/* ── Fasilitas ────────────────────────────────────────────────── */}
        {place.facilities.length > 0 && (
          <section className="bg-white rounded-2xl border border-gray-100 p-5 mb-4 shadow-sm">
            <h2 className="font-heading font-semibold text-gray-700 text-base mb-4 flex items-center gap-2">
              <span>🏗️</span> Fasilitas
            </h2>
            <div className="flex flex-wrap gap-2">
              {place.facilities.map((f) => (
                <span
                  key={f}
                  className="text-sm px-3 py-1.5 bg-blue-50 text-blue-700 rounded-full border border-blue-100"
                >
                  {f}
                </span>
              ))}
            </div>
          </section>
        )}

        {/* ── Informasi Harga ──────────────────────────────────────────── */}
        {place.price_items.length > 0 && (
          <section className="bg-white rounded-2xl border border-gray-100 p-5 mb-4 shadow-sm">
            <h2 className="font-heading font-semibold text-gray-700 text-base mb-4 flex items-center gap-2">
              <span>💰</span> Informasi Harga
            </h2>
            <div className="rounded-xl overflow-hidden border border-gray-100">
              {place.price_items.map((item, i) => (
                <div
                  key={i}
                  className={`flex justify-between items-center px-4 py-3 text-sm ${
                    i % 2 === 0 ? "bg-white" : "bg-gray-50"
                  }`}
                >
                  <div>
                    <span className="text-gray-700">{item.item}</span>
                    {item.kategori && (
                      <span className="ml-2 text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full">
                        {item.kategori}
                      </span>
                    )}
                  </div>
                  <span className="font-semibold text-gray-800">
                    Rp{item.harga.toLocaleString("id-ID")}
                  </span>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* ── Ringkasan Ulasan ─────────────────────────────────────────── */}
        {place.teks_profil && (
          <section className="bg-white rounded-2xl border border-gray-100 p-5 mb-4 shadow-sm">
            <h2 className="font-heading font-semibold text-gray-700 text-base mb-4 flex items-center gap-2">
              <span>💬</span> Ringkasan dari Ulasan
            </h2>
            <p className="text-gray-600 text-sm leading-relaxed whitespace-pre-line">
              {place.teks_profil}
            </p>
          </section>
        )}

        {/* Bottom CTA */}
        <div className="mt-6 pt-4">
          <CTAButtons
            gmaps_link={place.gmaps_link}
            whatsapp={place.whatsapp}
            website={place.website}
            nama_tempat={place.nama_tempat}
          />
        </div>
      </div>
    </main>
  );
}
