"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { type PlaceSummary } from "@/lib/api";
import AspectBadge from "./AspectBadge";

interface Props {
  place: PlaceSummary;
  showRank?: boolean;
}

const PLACEHOLDER =
  "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='150' viewBox='0 0 200 150'%3E%3Crect width='200' height='150' fill='%23e8f5e9'/%3E%3Ctext x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' font-size='40'%3E🏕️%3C/text%3E%3C/svg%3E";

export default function PlaceCard({ place, showRank = true }: Props) {
  const router = useRouter();
  const [imgError, setImgError] = useState(false);

  const handleClick = () => {
    router.push(`/place/${encodeURIComponent(place.nama_tempat)}`);
  };

  const stars = Math.round(place.rating_rata2);

  return (
    <div
      onClick={handleClick}
      className="
        group bg-white rounded-2xl border border-gray-100 shadow-sm
        flex gap-0 overflow-hidden cursor-pointer
        hover:shadow-lg hover:border-forest-200
        transition-all duration-200 active:scale-[0.99]
      "
    >
      {/* Foto */}
      <div className="relative w-32 sm:w-40 flex-shrink-0">
        <img
          src={imgError || !place.photo_url ? PLACEHOLDER : place.photo_url}
          alt={place.nama_tempat}
          onError={() => setImgError(true)}
          className="w-full h-full object-cover"
        />
        {/* Rank badge */}
        {showRank && (
          <span className="absolute top-2 left-2 bg-forest-700 text-white text-xs font-bold px-2 py-0.5 rounded-full">
            #{place.rank}
          </span>
        )}
      </div>

      {/* Info */}
      <div className="flex-1 min-w-0 p-4 flex flex-col justify-between">
        <div>
          {/* Nama & Lokasi */}
          <h3 className="font-heading font-semibold text-gray-800 text-base leading-snug group-hover:text-forest-700 transition-colors line-clamp-2">
            {place.nama_tempat}
          </h3>
          <p className="text-sm text-gray-400 mt-0.5 flex items-center gap-1">
            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            {place.lokasi}
          </p>
        </div>

        {/* Rating */}
        <div className="flex items-center gap-2 mt-2">
          <div className="flex text-amber-400 text-xs">
            {Array.from({ length: 5 }).map((_, i) => (
              <span key={i}>{i < stars ? "★" : "☆"}</span>
            ))}
          </div>
          <span className="text-sm font-semibold text-amber-500">
            {place.rating_rata2.toFixed(1)}
          </span>
          <span className="text-xs text-gray-400">({place.jumlah_ulasan} ulasan)</span>
        </div>

        {/* Aspek cocok */}
        {place.aspek_cocok.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-2">
            {place.aspek_cocok.slice(0, 3).map((aspek) => (
              <AspectBadge key={aspek} label={aspek} />
            ))}
          </div>
        )}

        {/* Harga & Maps */}
        <div className="flex items-center justify-between mt-3 pt-2 border-t border-gray-50">
          <p className="text-sm text-gray-600 font-medium">
            {place.price_min
              ? `Mulai Rp${place.price_min.toLocaleString("id-ID")}`
              : "Info harga belum tersedia"}
          </p>
          {place.gmaps_link && (
            <a
              href={place.gmaps_link}
              target="_blank"
              rel="noopener noreferrer"
              onClick={(e) => e.stopPropagation()}
              className="text-xs text-forest-700 hover:text-forest-900 flex items-center gap-1 transition-colors"
            >
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
              </svg>
              Maps
            </a>
          )}
        </div>
      </div>
    </div>
  );
}
