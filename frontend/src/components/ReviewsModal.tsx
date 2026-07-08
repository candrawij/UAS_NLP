"use client";
import { useEffect, useState } from "react";
import { adminGetReviews, type ReviewListResponse } from "@/lib/api";
import LoadingSpinner from "./LoadingSpinner";

interface Props {
  nama_tempat: string;
  password: string;
  onClose: () => void;
}

export default function ReviewsModal({ nama_tempat, password, onClose }: Props) {
  const [data, setData] = useState<ReviewListResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    adminGetReviews(nama_tempat, password)
      .then((res) => setData(res))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [nama_tempat, password]);

  const getSentimentColor = (sentimen: string) => {
    switch (sentimen.toLowerCase()) {
      case "positif": return "bg-forest-100 text-forest-700";
      case "negatif": return "bg-red-100 text-red-700";
      default: return "bg-amber-100 text-amber-700";
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-3xl max-h-[85vh] flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-200">
        
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between bg-gray-50/50">
          <div>
            <h2 className="font-heading font-bold text-lg text-gray-800">
              Ulasan: {nama_tempat}
            </h2>
            {data && (
              <p className="text-sm text-gray-500">
                {data.total_reviews} ulasan diproses NLP
              </p>
            )}
          </div>
          <button 
            onClick={onClose}
            className="p-2 hover:bg-gray-200 rounded-full transition-colors text-gray-500"
          >
            ✕
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6 bg-gray-50">
          {loading && (
            <div className="flex flex-col items-center justify-center h-40 gap-3">
              <LoadingSpinner size="md" />
              <p className="text-sm text-gray-500">Memuat data dari CSV...</p>
            </div>
          )}

          {error && (
            <div className="bg-red-50 text-red-600 p-4 rounded-xl text-sm border border-red-100">
              {error}
            </div>
          )}

          {data && data.reviews.length === 0 && (
            <div className="text-center py-10 text-gray-500">
              Tidak ada ulasan untuk tempat ini.
            </div>
          )}

          {data && data.reviews.length > 0 && (
            <div className="space-y-4">
              {data.reviews.map((rev, i) => (
                <div key={i} className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow">
                  
                  {/* Review Header */}
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <span className="text-amber-500 text-sm font-bold">★ {rev.rating}</span>
                      <span className="text-gray-300">•</span>
                      <span className="text-gray-400 text-xs">{rev.waktu.split(" ")[0]}</span>
                    </div>
                    <span className={`px-2.5 py-1 rounded-lg text-xs font-semibold capitalize ${getSentimentColor(rev.sentimen)}`}>
                      {rev.sentimen}
                    </span>
                  </div>

                  {/* Text */}
                  <p className="text-gray-700 text-sm leading-relaxed mb-4">
                    {rev.teks}
                  </p>

                  {/* Aspects */}
                  {rev.aspek_relevan.length > 0 && (
                    <div className="flex flex-wrap gap-1.5">
                      {rev.aspek_relevan.map((asp, j) => (
                        <span key={j} className="px-2 py-1 bg-gray-100 text-gray-600 rounded-md text-[11px] capitalize">
                          {asp}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
