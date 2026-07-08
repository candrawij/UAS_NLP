"use client";
import { useRouter } from "next/navigation";

interface Props {
  queries: string[];
}

export default function SuggestedQueries({ queries }: Props) {
  const router = useRouter();

  if (queries.length === 0) return null;

  return (
    <div className="mt-8 p-5 bg-forest-50 rounded-2xl border border-forest-100">
      <p className="text-sm font-semibold text-forest-700 mb-3 flex items-center gap-2">
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/>
        </svg>
        Mungkin Anda juga tertarik:
      </p>
      <div className="flex flex-col gap-2">
        {queries.map((q) => (
          <button
            key={q}
            onClick={() => router.push(`/results?q=${encodeURIComponent(q)}`)}
            className="
              text-left text-sm text-forest-700 px-4 py-2.5
              bg-white rounded-xl border border-forest-200
              hover:bg-forest-100 hover:border-forest-300
              transition-all duration-150 group flex items-center justify-between
            "
          >
            <span>{q}</span>
            <svg className="w-4 h-4 text-forest-400 group-hover:translate-x-0.5 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7"/>
            </svg>
          </button>
        ))}
      </div>
    </div>
  );
}
