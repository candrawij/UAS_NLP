"use client";
import { useEffect, useState, useMemo } from "react";
import { useRouter } from "next/navigation";
import { getAllPlaces, type PlaceDetail } from "@/lib/api";
import LoadingSpinner from "@/components/LoadingSpinner";

const PLACEHOLDER =
  "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='400' height='300' viewBox='0 0 400 300'%3E%3Crect width='400' height='300' fill='%23e8f5e9'/%3E%3Ctext x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' font-size='60'%3E🏕️%3C/text%3E%3C/svg%3E";

type SortKey = "rating" | "ulasan" | "nama";

export default function CatalogPage() {
  const router = useRouter();
  const [places, setPlaces]     = useState<PlaceDetail[]>([]);
  const [loading, setLoading]   = useState(true);
  const [error, setError]       = useState<string | null>(null);
  const [filterLokasi, setFilterLokasi] = useState("");
  const [filterRating, setFilterRating] = useState(0);
  const [sortBy, setSortBy]     = useState<SortKey>("rating");
  const [imgErrors, setImgErrors] = useState<Record<string, boolean>>({});

  useEffect(() => {
    getAllPlaces()
      .then((res) => setPlaces(res.places))
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  // Unique lokasi for filter dropdown
  const lokasiOptions = useMemo(() => {
    const locs = new Set(places.map((p) => {
      const parts = p.lokasi.split(",");
      return parts[parts.length - 1]?.trim() ?? p.lokasi;
    }));
    return Array.from(locs).sort();
  }, [places]);

  // Filtered + sorted
  const filtered = useMemo(() => {
    let result = places.filter((p) => {
      const locMatch = filterLokasi
        ? p.lokasi.toLowerCase().includes(filterLokasi.toLowerCase())
        : true;
      const ratingMatch = p.rating_rata2 >= filterRating;
      return locMatch && ratingMatch;
    });

    result = [...result].sort((a, b) => {
      if (sortBy === "rating")  return b.rating_rata2  - a.rating_rata2;
      if (sortBy === "ulasan")  return b.jumlah_ulasan - a.jumlah_ulasan;
      if (sortBy === "nama")    return a.nama_tempat.localeCompare(b.nama_tempat);
      return 0;
    });

    return result;
  }, [places, filterLokasi, filterRating, sortBy]);

  return (
    <main className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-forest-900 text-white py-12">
        <div className="max-w-6xl mx-auto px-4">
          <h1 className="font-heading font-bold text-3xl mb-2">Katalog Tempat Kemah</h1>
          <p className="text-forest-200 text-sm">
            {loading ? "Memuat..." : `${filtered.length} dari ${places.length} tempat kemah`}
          </p>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-4 py-8">
        {/* Filters */}
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 mb-6 flex flex-wrap gap-4">
          {/* Lokasi filter */}
          <div className="flex-1 min-w-[160px]">
            <label className="text-xs text-gray-500 font-medium block mb-1">Lokasi</label>
            <select
              value={filterLokasi}
              onChange={(e) => setFilterLokasi(e.target.value)}
              className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 text-gray-700 focus:outline-none focus:ring-2 focus:ring-forest-400"
            >
              <option value="">Semua lokasi</option>
              {lokasiOptions.map((loc) => (
                <option key={loc} value={loc}>{loc}</option>
              ))}
            </select>
          </div>

          {/* Rating filter */}
          <div className="flex-1 min-w-[160px]">
            <label className="text-xs text-gray-500 font-medium block mb-1">
              Rating minimum: {filterRating > 0 ? `${filterRating}★` : "Semua"}
            </label>
            <input
              type="range"
              min={0}
              max={5}
              step={0.5}
              value={filterRating}
              onChange={(e) => setFilterRating(Number(e.target.value))}
              className="w-full accent-forest-600"
            />
          </div>

          {/* Sort */}
          <div className="flex-1 min-w-[160px]">
            <label className="text-xs text-gray-500 font-medium block mb-1">Urutkan</label>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as SortKey)}
              className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 text-gray-700 focus:outline-none focus:ring-2 focus:ring-forest-400"
            >
              <option value="rating">Rating tertinggi</option>
              <option value="ulasan">Jumlah ulasan terbanyak</option>
              <option value="nama">Nama A-Z</option>
            </select>
          </div>

          {/* Reset */}
          {(filterLokasi || filterRating > 0) && (
            <button
              onClick={() => { setFilterLokasi(""); setFilterRating(0); }}
              className="self-end text-sm text-red-500 hover:text-red-700 px-3 py-2 transition-colors"
            >
              Reset filter
            </button>
          )}
        </div>

        {/* Loading */}
        {loading && (
          <div className="flex justify-center py-24">
            <LoadingSpinner size="lg" text="Memuat katalog..." />
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-center text-red-600">
            {error}
          </div>
        )}

        {/* Grid */}
        {!loading && !error && (
          <>
            {filtered.length === 0 ? (
              <div className="text-center py-24 text-gray-400">
                <p className="text-4xl mb-4">🔍</p>
                <p className="font-medium">Tidak ada tempat yang cocok dengan filter ini.</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {filtered.map((place) => (
                  <div
                    key={place.nama_tempat}
                    onClick={() => router.push(`/place/${encodeURIComponent(place.nama_tempat)}`)}
                    className="
                      bg-white rounded-2xl border border-gray-100 shadow-sm
                      overflow-hidden cursor-pointer
                      hover:shadow-lg hover:border-forest-200
                      transition-all duration-200 group
                    "
                  >
                    {/* Photo */}
                    <div className="relative h-44">
                      <img
                        src={imgErrors[place.nama_tempat] || !place.photo_url ? PLACEHOLDER : place.photo_url}
                        alt={place.nama_tempat}
                        onError={() => setImgErrors((prev) => ({ ...prev, [place.nama_tempat]: true }))}
                        className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                      />
                      <div className="absolute bottom-2 right-2 bg-white/90 backdrop-blur-sm rounded-lg px-2 py-1 text-xs font-semibold text-amber-600 flex items-center gap-1">
                        ★ {place.rating_rata2.toFixed(1)}
                      </div>
                    </div>
                    {/* Info */}
                    <div className="p-4">
                      <h3 className="font-heading font-semibold text-gray-800 text-sm leading-snug line-clamp-2 group-hover:text-forest-700 transition-colors">
                        {place.nama_tempat}
                      </h3>
                      <p className="text-xs text-gray-400 mt-1 flex items-center gap-1">
                        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                            d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                        </svg>
                        {place.lokasi}
                      </p>
                      <p className="text-xs text-gray-400 mt-1">{place.jumlah_ulasan} ulasan</p>
                      {/* Facilities preview */}
                      {place.facilities.length > 0 && (
                        <div className="flex flex-wrap gap-1 mt-2">
                          {place.facilities.slice(0, 3).map((f) => (
                            <span key={f} className="text-xs px-2 py-0.5 bg-forest-50 text-forest-600 rounded-full border border-forest-100">
                              {f}
                            </span>
                          ))}
                          {place.facilities.length > 3 && (
                            <span className="text-xs px-2 py-0.5 text-gray-400">
                              +{place.facilities.length - 3}
                            </span>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </>
        )}
      </div>
    </main>
  );
}
