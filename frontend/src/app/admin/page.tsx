"use client";
import { useState } from "react";
import {
  adminListPlaces,
  adminDeletePlace,
  adminRebuildIndex,
  type PlaceDetail,
} from "@/lib/api";
import LoadingSpinner from "@/components/LoadingSpinner";
import PlaceEditModal from "@/components/PlaceEditModal";
import ReviewsModal from "@/components/ReviewsModal";
import EvaluasiTab from "@/components/EvaluasiTab";

export default function AdminPage() {
  const [password, setPassword]   = useState("");
  const [authed, setAuthed]       = useState(false);
  const [authError, setAuthError] = useState("");
  const [places, setPlaces]       = useState<PlaceDetail[]>([]);
  const [loading, setLoading]     = useState(false);
  const [message, setMessage]     = useState<{ text: string; type: "success" | "error" } | null>(null);
  const [rebuildLoading, setRebuildLoading] = useState(false);
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null);
  
  const [editPlace, setEditPlace] = useState<PlaceDetail | null>(null);
  const [viewReviews, setViewReviews] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"places" | "evaluation">("places");

  const [searchQuery, setSearchQuery] = useState("");
  const [sortConfig, setSortConfig] = useState<{ key: keyof PlaceDetail; direction: "asc" | "desc" } | null>(null);

  const showMessage = (text: string, type: "success" | "error") => {
    setMessage({ text, type });
    setTimeout(() => setMessage(null), 4000);
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setAuthError("");
    try {
      const res = await adminListPlaces(password);
      setPlaces(res.places);
      setAuthed(true);
    } catch (err: unknown) {
      setAuthError(err instanceof Error ? err.message : "Login gagal.");
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (nama: string) => {
    if (deleteConfirm !== nama) {
      setDeleteConfirm(nama);
      return;
    }
    try {
      await adminDeletePlace(nama, password);
      setPlaces((prev) => prev.filter((p) => p.nama_tempat !== nama));
      showMessage(`Tempat "${nama}" berhasil dihapus.`, "success");
    } catch (err: unknown) {
      showMessage(err instanceof Error ? err.message : "Gagal menghapus.", "error");
    }
    setDeleteConfirm(null);
  };

  const handleRebuild = async () => {
    setRebuildLoading(true);
    try {
      const res = await adminRebuildIndex(password);
      showMessage(res.message, "success");
    } catch (err: unknown) {
      showMessage(err instanceof Error ? err.message : "Gagal rebuild.", "error");
    } finally {
      setRebuildLoading(false);
    }
  };

  const handleEditSuccess = (updated: PlaceDetail) => {
    setPlaces(prev => prev.map(p => p.nama_tempat === updated.nama_tempat ? updated : p));
    setEditPlace(null);
    showMessage(`Tempat "${updated.nama_tempat}" berhasil diperbarui.`, "success");
  };

  const requestSort = (key: keyof PlaceDetail) => {
    let direction: "asc" | "desc" = "asc";
    if (sortConfig && sortConfig.key === key && sortConfig.direction === "asc") {
      direction = "desc";
    }
    setSortConfig({ key, direction });
  };

  const filteredAndSortedPlaces = [...places]
    .filter(place => 
      place.nama_tempat.toLowerCase().includes(searchQuery.toLowerCase()) || 
      place.lokasi.toLowerCase().includes(searchQuery.toLowerCase())
    )
    .sort((a, b) => {
      if (!sortConfig) return 0;
      const aValue = a[sortConfig.key] || "";
      const bValue = b[sortConfig.key] || "";
      if (aValue < bValue) return sortConfig.direction === "asc" ? -1 : 1;
      if (aValue > bValue) return sortConfig.direction === "asc" ? 1 : -1;
      return 0;
    });

  // ── Login Form ─────────────────────────────────────────────────────────────
  if (!authed) {
    return (
      <main className="min-h-screen bg-gray-50 flex items-center justify-center px-4">
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-8 w-full max-w-sm">
          <div className="text-center mb-6">
            <p className="text-3xl mb-2">🔒</p>
            <h1 className="font-heading font-bold text-gray-800 text-xl">Admin Panel</h1>
            <p className="text-gray-400 text-sm mt-1">Masukkan password admin untuk melanjutkan</p>
          </div>
          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="text-sm font-medium text-gray-600 block mb-1">Password</label>
              <input
                type="password"
                id="admin-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                required
                className="
                  w-full border border-gray-200 rounded-xl px-4 py-3
                  text-gray-800 focus:outline-none focus:ring-2 focus:ring-forest-500
                "
              />
            </div>
            {authError && (
              <p className="text-sm text-red-500 bg-red-50 px-3 py-2 rounded-lg">{authError}</p>
            )}
            <button
              type="submit"
              disabled={loading}
              id="admin-login-btn"
              className="
                w-full py-3 bg-forest-700 text-white rounded-xl font-semibold
                hover:bg-forest-900 disabled:opacity-50 transition-colors
              "
            >
              {loading ? "Memverifikasi..." : "Masuk"}
            </button>
          </form>
        </div>
      </main>
    );
  }

  // ── Admin Dashboard ────────────────────────────────────────────────────────
  return (
    <main className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-forest-900 text-white pt-8 pb-0">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h1 className="font-heading font-bold text-2xl">Admin Panel</h1>
              <p className="text-forest-200 text-sm mt-1">{places.length} tempat kemah terdaftar</p>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={handleRebuild}
                disabled={rebuildLoading}
                className="
                  flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium
                  bg-white/15 border border-white/25 text-white
                  hover:bg-white/25 disabled:opacity-50 transition-colors
                "
              >
                {rebuildLoading ? (
                  <LoadingSpinner size="sm" />
                ) : (
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                      d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                )}
                Reload Index
              </button>
              <button
                onClick={() => { setAuthed(false); setPassword(""); }}
                className="px-4 py-2 text-sm text-white/70 hover:text-white transition-colors"
              >
                Logout
              </button>
            </div>
          </div>

          {/* Tab Navigation */}
          <div className="flex gap-1">
            <button
              id="tab-places"
              onClick={() => setActiveTab("places")}
              className={`px-5 py-2.5 text-sm font-medium rounded-t-xl transition-colors ${
                activeTab === "places"
                  ? "bg-gray-50 text-forest-900"
                  : "text-white/70 hover:text-white hover:bg-white/10"
              }`}
            >
              🗺️ Manajemen Tempat
            </button>
            <button
              id="tab-evaluation"
              onClick={() => setActiveTab("evaluation")}
              className={`px-5 py-2.5 text-sm font-medium rounded-t-xl transition-colors ${
                activeTab === "evaluation"
                  ? "bg-gray-50 text-forest-900"
                  : "text-white/70 hover:text-white hover:bg-white/10"
              }`}
            >
              📊 Evaluasi Model
            </button>
          </div>
        </div>
      </div>

      {/* Message toast */}
      {message && (
        <div className={`
          fixed top-20 right-4 z-50 px-5 py-3 rounded-xl shadow-lg text-sm font-medium
          ${message.type === "success" ? "bg-green-600 text-white" : "bg-red-600 text-white"}
          transition-all duration-300
        `}>
          {message.text}
        </div>
      )}

      <div className="max-w-6xl mx-auto px-4 py-8">

        {/* ── Evaluasi Tab ─────────────────────────────────────────── */}
        {activeTab === "evaluation" && (
          <EvaluasiTab password={password} />
        )}

        {/* ── Manajemen Tempat Tab ─────────────────────────────────── */}
        {activeTab === "places" && (<>
        {/* Toolbar: Search */}
        <div className="mb-6 flex flex-col sm:flex-row items-center gap-4 justify-between bg-white p-4 rounded-2xl border border-gray-100 shadow-sm">
          <div className="relative w-full sm:w-96">
            <input
              type="text"
              placeholder="Cari nama atau lokasi..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-forest-500 focus:outline-none"
            />
            <svg className="w-5 h-5 text-gray-400 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>
          <div className="text-sm text-gray-500">
            Menampilkan {filteredAndSortedPlaces.length} dari {places.length} tempat
          </div>
        </div>

        {/* Table */}
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-100 select-none">
                <tr>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">#</th>
                  <th 
                    className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide cursor-pointer hover:bg-gray-100 transition-colors"
                    onClick={() => requestSort("nama_tempat")}
                  >
                    Nama Tempat {sortConfig?.key === "nama_tempat" ? (sortConfig.direction === "asc" ? "↑" : "↓") : ""}
                  </th>
                  <th 
                    className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide hidden sm:table-cell cursor-pointer hover:bg-gray-100 transition-colors"
                    onClick={() => requestSort("lokasi")}
                  >
                    Lokasi {sortConfig?.key === "lokasi" ? (sortConfig.direction === "asc" ? "↑" : "↓") : ""}
                  </th>
                  <th 
                    className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide cursor-pointer hover:bg-gray-100 transition-colors"
                    onClick={() => requestSort("rating_rata2")}
                  >
                    Rating {sortConfig?.key === "rating_rata2" ? (sortConfig.direction === "asc" ? "↑" : "↓") : ""}
                  </th>
                  <th 
                    className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide hidden md:table-cell cursor-pointer hover:bg-gray-100 transition-colors"
                    onClick={() => requestSort("jumlah_ulasan")}
                  >
                    Ulasan {sortConfig?.key === "jumlah_ulasan" ? (sortConfig.direction === "asc" ? "↑" : "↓") : ""}
                  </th>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Aksi</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {filteredAndSortedPlaces.map((place, i) => (
                  <tr key={place.nama_tempat} className="hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-3 text-gray-400">{i + 1}</td>
                    <td className="px-4 py-3">
                      <a
                        href={`/place/${encodeURIComponent(place.nama_tempat)}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="font-medium text-gray-800 hover:text-forest-700 transition-colors"
                      >
                        {place.nama_tempat}
                      </a>
                    </td>
                    <td className="px-4 py-3 text-gray-500 hidden sm:table-cell">{place.lokasi}</td>
                    <td className="px-4 py-3">
                      <span className="text-amber-500 font-semibold">★ {place.rating_rata2.toFixed(1)}</span>
                    </td>
                    <td className="px-4 py-3 text-gray-500 hidden md:table-cell">{place.jumlah_ulasan}</td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => setEditPlace(place)}
                          className="text-xs px-2.5 py-1.5 bg-blue-50 text-blue-600 rounded-lg hover:bg-blue-100 transition-colors"
                        >
                          Edit
                        </button>
                        <button
                          onClick={() => setViewReviews(place.nama_tempat)}
                          className="text-xs px-2.5 py-1.5 bg-purple-50 text-purple-600 rounded-lg hover:bg-purple-100 transition-colors"
                        >
                          Ulasan
                        </button>
                        <button
                          onClick={() => handleDelete(place.nama_tempat)}
                          className={`
                            text-xs px-2.5 py-1.5 rounded-lg transition-colors
                            ${deleteConfirm === place.nama_tempat
                              ? "bg-red-600 text-white"
                              : "bg-red-50 text-red-600 hover:bg-red-100"
                            }
                          `}
                        >
                          {deleteConfirm === place.nama_tempat ? "Konfirmasi?" : "Hapus"}
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {places.length === 0 && (
            <div className="text-center py-12 text-gray-400">
              Belum ada tempat kemah terdaftar.
            </div>
          )}
        </div>

        {/* Info */}
        <div className="mt-6 bg-amber-50 border border-amber-200 rounded-2xl p-4 text-sm text-amber-700">
          <p className="font-semibold mb-1">ℹ️ Catatan Admin</p>
          <ul className="text-amber-600 space-y-1 text-xs list-disc list-inside">
            <li>Gunakan tombol <strong>Edit</strong> untuk menambahkan data Harga, Fasilitas, Link Maps, dll.</li>
            <li>Gunakan tombol <strong>Ulasan</strong> untuk memverifikasi hasil pemrosesan NLP (Sentimen dan Aspek).</li>
            <li>Untuk rebuild FAISS index (setelah pipeline SAGCN di-run ulang), klik tombol <strong>Reload Index</strong>.</li>
          </ul>
        </div>
        </>)}
      </div>
      
      {/* Modals */}
      {editPlace && (
        <PlaceEditModal 
          place={editPlace} 
          password={password}
          onClose={() => setEditPlace(null)} 
          onSuccess={handleEditSuccess}
        />
      )}
      
      {viewReviews && (
        <ReviewsModal
          nama_tempat={viewReviews}
          password={password}
          onClose={() => setViewReviews(null)}
        />
      )}
    </main>
  );
}
