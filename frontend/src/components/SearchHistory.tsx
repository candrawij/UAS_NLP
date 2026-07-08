"use client";
import { useRouter } from "next/navigation";
import { getHistory, clearHistory } from "@/lib/history";
import { useState, useEffect } from "react";

export default function SearchHistory() {
  const router = useRouter();
  const [history, setHistory] = useState<string[]>([]);

  useEffect(() => {
    setHistory(getHistory());
  }, []);

  if (history.length === 0) return null;

  const handleClear = () => {
    clearHistory();
    setHistory([]);
  };

  return (
    <div className="mt-6">
      <div className="flex items-center justify-between mb-3">
        <p className="text-sm font-semibold text-gray-500 flex items-center gap-1.5">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
              d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          Pencarian Terakhir
        </p>
        <button
          onClick={handleClear}
          className="text-xs text-gray-400 hover:text-red-500 transition-colors"
        >
          Hapus semua
        </button>
      </div>
      <div className="flex flex-wrap gap-2">
        {history.map((q) => (
          <button
            key={q}
            onClick={() => router.push(`/results?q=${encodeURIComponent(q)}`)}
            className="
              flex items-center gap-1.5 px-3 py-1.5
              bg-white border border-gray-200 rounded-full text-sm text-gray-600
              hover:border-forest-300 hover:text-forest-700 hover:bg-forest-50
              transition-all duration-150
            "
          >
            <svg className="w-3 h-3 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
            </svg>
            {q}
          </button>
        ))}
      </div>
    </div>
  );
}
