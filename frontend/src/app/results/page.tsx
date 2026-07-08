"use client";
import { useEffect, useState, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import {
  getRecommendations,
  type RecommendResponse,
} from "@/lib/api";
import PlaceCard from "@/components/PlaceCard";
import SuggestedQueries from "@/components/SuggestedQueries";
import LoadingSpinner from "@/components/LoadingSpinner";

function ResultsContent() {
  const params = useSearchParams();
  const router = useRouter();
  const query  = params.get("q") ?? "";

  const [data, setData]       = useState<RecommendResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState<string | null>(null);

  useEffect(() => {
    if (!query) {
      setLoading(false);
      return;
    }
    setLoading(true);
    setError(null);
    setData(null);

    getRecommendations(query, 10)
      .then(setData)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [query]);

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="max-w-3xl mx-auto px-4 py-8">

        {/* Back + Query header */}
        <div className="mb-6">
          <button
            onClick={() => router.push("/")}
            className="flex items-center gap-1.5 text-forest-700 hover:text-forest-900 text-sm mb-4 transition-colors"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7"/>
            </svg>
            Cari Lagi
          </button>

          <h1 className="font-heading font-semibold text-gray-800 text-xl">
            Hasil untuk:{" "}
            <span className="text-forest-700">&quot;{query}&quot;</span>
          </h1>

          {data && !loading && (
            <p className="text-sm text-gray-400 mt-1 flex items-center gap-3">
              <span>{data.total_results} tempat ditemukan</span>
              <span>·</span>
              <span>{data.duration_ms.toFixed(0)}ms</span>
            </p>
          )}
        </div>

        {/* Loading */}
        {loading && (
          <div className="flex justify-center py-24">
            <LoadingSpinner size="lg" text="Mencari tempat kemah terbaik untuk Anda..." />
          </div>
        )}

        {/* Error */}
        {error && !loading && (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-center">
            <p className="text-red-600 font-medium mb-2">Terjadi Kesalahan</p>
            <p className="text-red-500 text-sm mb-4">{error}</p>
            <button
              onClick={() => {
                setLoading(true);
                getRecommendations(query)
                  .then(setData)
                  .catch((e: Error) => setError(e.message))
                  .finally(() => setLoading(false));
              }}
              className="px-4 py-2 bg-red-600 text-white text-sm rounded-lg hover:bg-red-700 transition-colors"
            >
              Coba Lagi
            </button>
          </div>
        )}

        {/* Empty results */}
        {data && !loading && data.results.length === 0 && (
          <div className="text-center py-24">
            <p className="text-5xl mb-4">🔍</p>
            <h2 className="font-heading font-semibold text-gray-700 text-lg mb-2">
              Tidak ada hasil ditemukan
            </h2>
            <p className="text-gray-400 text-sm mb-6">
              Coba gunakan kata kunci yang berbeda atau lebih spesifik.
            </p>
            <button
              onClick={() => router.push("/")}
              className="px-5 py-2.5 bg-forest-700 text-white rounded-xl text-sm font-medium hover:bg-forest-900 transition-colors"
            >
              Kembali ke Beranda
            </button>
          </div>
        )}

        {/* Results list */}
        {data && !loading && data.results.length > 0 && (
          <>
            <div className="space-y-4">
              {data.results.map((place) => (
                <PlaceCard key={place.nama_tempat} place={place} />
              ))}
            </div>

            {/* Suggested queries */}
            <SuggestedQueries queries={data.suggested_queries} />
          </>
        )}

        {/* No query */}
        {!query && !loading && (
          <div className="text-center py-24 text-gray-400">
            <p>Tidak ada query pencarian. Kembali ke{" "}
              <button onClick={() => router.push("/")} className="text-forest-600 underline">
                beranda
              </button>.
            </p>
          </div>
        )}
      </div>
    </main>
  );
}

export default function ResultsPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen flex items-center justify-center">
          <LoadingSpinner size="lg" text="Memuat hasil..." />
        </div>
      }
    >
      <ResultsContent />
    </Suspense>
  );
}
