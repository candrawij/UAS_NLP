"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { addToHistory } from "@/lib/history";

interface SearchBarProps {
  initialQuery?: string;
  size?: "hero" | "compact";
  placeholder?: string;
}

export default function SearchBar({
  initialQuery = "",
  size = "hero",
  placeholder = "Deskripsikan tempat kemah impian Anda...",
}: SearchBarProps) {
  const [query, setQuery]   = useState(initialQuery);
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const q = query.trim();
    if (!q || q.length < 3) return;
    setLoading(true);
    addToHistory(q);
    router.push(`/results?q=${encodeURIComponent(q)}`);
  };

  const isHero = size === "hero";

  return (
    <form onSubmit={handleSubmit} className="w-full">
      <div className={`flex gap-2 ${isHero ? "flex-col sm:flex-row" : ""}`}>
        <div className="relative flex-1">
          {/* Search icon */}
          <svg
            className={`absolute left-4 top-1/2 -translate-y-1/2 text-gray-400 ${isHero ? "w-5 h-5" : "w-4 h-4"}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={placeholder}
            minLength={3}
            className={`
              w-full bg-white border border-gray-200 rounded-xl shadow-sm
              text-gray-800 placeholder:text-gray-400
              focus:outline-none focus:ring-2 focus:ring-forest-500 focus:border-transparent
              transition-shadow
              ${isHero ? "py-4 pl-12 pr-4 text-base" : "py-3 pl-10 pr-4 text-sm"}
            `}
          />
        </div>
        <button
          type="submit"
          disabled={loading || query.trim().length < 3}
          className={`
            bg-forest-700 text-white font-semibold rounded-xl
            hover:bg-forest-900 disabled:opacity-50 disabled:cursor-not-allowed
            transition-all duration-200 active:scale-95 flex-shrink-0
            ${isHero ? "px-8 py-4 text-base" : "px-5 py-3 text-sm"}
          `}
        >
          {loading ? (
            <span className="flex items-center gap-2">
              <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"/>
              </svg>
              Mencari...
            </span>
          ) : (
            "Cari Tempat"
          )}
        </button>
      </div>
    </form>
  );
}
