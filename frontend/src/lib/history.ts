/**
 * frontend/src/lib/history.ts
 * Manajemen riwayat pencarian di localStorage.
 * Max 10 query, deduplicate case-insensitive.
 */

const STORAGE_KEY = "camping_search_history";
const MAX_HISTORY = 10;

export function getHistory(): string[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

export function addToHistory(query: string): void {
  if (typeof window === "undefined") return;
  try {
    const q = query.trim();
    if (!q) return;
    // Hapus duplikat (case-insensitive), pindahkan ke urutan pertama
    const history = getHistory().filter(
      (h) => h.toLowerCase() !== q.toLowerCase()
    );
    history.unshift(q);
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(history.slice(0, MAX_HISTORY))
    );
  } catch {
    // localStorage tidak tersedia (private mode) — abaikan
  }
}

export function clearHistory(): void {
  if (typeof window === "undefined") return;
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {}
}
