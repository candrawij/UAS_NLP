"use client";
import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { useState } from "react";

export default function Navbar() {
  const router   = useRouter();
  const pathname = usePathname();
  const [q, setQ] = useState("");

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!q.trim()) return;
    router.push(`/results?q=${encodeURIComponent(q.trim())}`);
    setQ("");
  };

  // Tampilkan search bar mini hanya di halaman selain beranda
  const showSearchBar = pathname !== "/";

  return (
    <nav className="sticky top-0 z-50 bg-white/90 backdrop-blur-md border-b border-gray-200 shadow-sm">
      <div className="max-w-6xl mx-auto px-4 h-16 flex items-center gap-4">
        {/* Logo */}
        <Link
          href="/"
          className="flex items-center gap-2 flex-shrink-0 font-heading font-bold text-forest-900 text-lg hover:text-forest-700 transition-colors"
        >
          <span className="text-2xl">🏕️</span>
          <span className="hidden sm:block">KemahKu</span>
        </Link>

        {/* Search bar mini (hanya di luar beranda) */}
        {showSearchBar && (
          <form onSubmit={handleSearch} className="flex-1 max-w-xl">
            <div className="flex items-center bg-gray-100 rounded-lg px-3 py-2 gap-2">
              <svg className="w-4 h-4 text-gray-400 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <input
                type="text"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="Cari tempat kemah..."
                className="bg-transparent flex-1 text-sm text-gray-700 outline-none placeholder:text-gray-400"
              />
            </div>
          </form>
        )}

        {/* Nav links */}
        <div className="flex items-center gap-1 ml-auto flex-shrink-0">
          <Link
            href="/catalog"
            className="px-3 py-2 text-sm font-medium text-gray-600 hover:text-forest-700 hover:bg-forest-50 rounded-lg transition-colors"
          >
            Katalog
          </Link>
          <Link
            href="/absa"
            className="px-3 py-2 text-sm font-medium text-gray-600 hover:text-forest-700 hover:bg-forest-50 rounded-lg transition-colors hidden md:block"
          >
            ABSA
          </Link>
          <Link
            href="/ner"
            className="px-3 py-2 text-sm font-medium text-gray-600 hover:text-forest-700 hover:bg-forest-50 rounded-lg transition-colors hidden md:block"
          >
            NER
          </Link>
          <Link
            href="/upload"
            className="px-3 py-2 text-sm font-medium text-gray-600 hover:text-forest-700 hover:bg-forest-50 rounded-lg transition-colors hidden lg:block"
          >
            Upload
          </Link>
          <Link
            href="/dashboard"
            className="px-3 py-2 text-sm font-medium text-gray-600 hover:text-forest-700 hover:bg-forest-50 rounded-lg transition-colors hidden lg:block"
          >
            Dashboard
          </Link>
          <Link
            href="/guide"
            className="px-3 py-2 text-sm font-medium text-gray-600 hover:text-forest-700 hover:bg-forest-50 rounded-lg transition-colors hidden sm:block"
          >
            Panduan
          </Link>
          <Link
            href="/about"
            className="px-3 py-2 text-sm font-medium text-gray-600 hover:text-forest-700 hover:bg-forest-50 rounded-lg transition-colors hidden sm:block"
          >
            Tentang
          </Link>
        </div>
      </div>
    </nav>
  );
}
