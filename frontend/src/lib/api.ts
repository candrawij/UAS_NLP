/**
 * frontend/src/lib/api.ts
 * Semua fungsi komunikasi dengan backend FastAPI.
 * Satu file ini yang tahu alamat backend — mudah diganti jika port berubah.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api";

// ── TypeScript Interfaces ─────────────────────────────────────────────────────

export interface PlaceSummary {
  rank:          number;
  nama_tempat:   string;
  lokasi:        string;
  similarity:    number;
  final_score:   number;
  rating_rata2:  number;
  jumlah_ulasan: number;
  gmaps_link:    string | null;
  photo_url:     string | null;
  aspek_cocok:   string[];
  price_min:     number | null;
}

export interface RecommendResponse {
  query:             string;
  total_results:     number;
  results:           PlaceSummary[];
  duration_ms:       number;
  suggested_queries: string[];
}

export interface AspekDetail {
  frekuensi:        number;
  skor:             number;
  sentimen_dominan: string;
}

export interface PlaceDetail {
  nama_tempat:   string;
  lokasi:        string;
  rating_rata2:  number;
  jumlah_ulasan: number;
  gmaps_link:    string | null;
  photo_url:     string | null;
  whatsapp:      string | null;
  website:       string | null;
  facilities:    string[];
  price_items:   { item: string; harga: number; kategori: string }[];
  aspek_profil:  Record<string, AspekDetail>;
  teks_profil:   string;
}

export interface PlaceListResponse {
  total:  number;
  places: PlaceDetail[];
}

// ── API Functions ─────────────────────────────────────────────────────────────

export async function getRecommendations(
  query: string,
  k: number = 10
): Promise<RecommendResponse> {
  const res = await fetch(`${API_BASE}/recommend`, {
    method:  "POST",
    headers: { "Content-Type": "application/json" },
    body:    JSON.stringify({ query, k }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
    throw new Error(err.detail ?? `API error: ${res.status}`);
  }
  return res.json();
}

export async function getPlaceDetail(namaTemp: string): Promise<PlaceDetail> {
  const encoded = encodeURIComponent(namaTemp);
  const res = await fetch(`${API_BASE}/places/${encoded}`);
  if (!res.ok) throw new Error(`Tempat tidak ditemukan: ${namaTemp}`);
  return res.json();
}

export async function getAllPlaces(): Promise<PlaceListResponse> {
  const res = await fetch(`${API_BASE}/places`);
  if (!res.ok) throw new Error("Gagal memuat daftar tempat.");
  return res.json();
}

export async function checkHealth(): Promise<{
  status: string;
  index_loaded: boolean;
  total_places: number;
}> {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error("Backend tidak tersedia.");
  return res.json();
}

// ── Admin API Functions ───────────────────────────────────────────────────────

export async function adminListPlaces(password: string): Promise<{ places: PlaceDetail[] }> {
  const res = await fetch(`${API_BASE}/admin/places`, {
    headers: { "X-Admin-Password": password },
  });
  if (res.status === 401) throw new Error("Password salah.");
  if (!res.ok) throw new Error("Gagal memuat data admin.");
  return res.json();
}

export async function adminDeletePlace(nama: string, password: string): Promise<void> {
  const res = await fetch(`${API_BASE}/admin/places/${encodeURIComponent(nama)}`, {
    method:  "DELETE",
    headers: { "X-Admin-Password": password },
  });
  if (res.status === 401) throw new Error("Password salah.");
  if (!res.ok) throw new Error("Gagal menghapus tempat.");
}

export async function adminRebuildIndex(password: string): Promise<{ message: string }> {
  const res = await fetch(`${API_BASE}/admin/rebuild-index`, {
    method:  "POST",
    headers: { "X-Admin-Password": password },
  });
  if (res.status === 401) throw new Error("Password salah.");
  if (!res.ok) throw new Error("Gagal rebuild index.");
  return res.json();
}

export async function adminUpdatePlace(nama: string, data: Partial<PlaceDetail>, password: string): Promise<{ message: string; place: PlaceDetail }> {
  const res = await fetch(`${API_BASE}/admin/places/${encodeURIComponent(nama)}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      "X-Admin-Password": password
    },
    body: JSON.stringify(data)
  });
  if (res.status === 401) throw new Error("Password salah.");
  if (!res.ok) throw new Error("Gagal menyimpan perubahan.");
  return res.json();
}

export interface ReviewItem {
  teks: string;
  rating: number;
  waktu: string;
  sentimen: string;
  aspek_relevan: string[];
}

export interface ReviewListResponse {
  nama_tempat: string;
  total_reviews: number;
  reviews: ReviewItem[];
}

export async function adminGetReviews(nama: string, password: string): Promise<ReviewListResponse> {
  const res = await fetch(`${API_BASE}/admin/places/${encodeURIComponent(nama)}/reviews`, {
    headers: { "X-Admin-Password": password },
  });
  if (res.status === 401) throw new Error("Password salah.");
  if (!res.ok) throw new Error("Gagal memuat daftar ulasan.");
  return res.json();
}

// ── ABSA API ──────────────────────────────────────────────────────────────────

export interface AbsaAspectResult {
  aspek: string;
  sentimen: string;
  kata_kunci: string[];
}

export interface AbsaResponse {
  text: string;
  results: AbsaAspectResult[];
  summary: {
    total_aspek: number;
    positif: number;
    negatif: number;
    netral: number;
    skor_bersih: number;
    kesan: string;
    duration_ms: number;
  };
}

export async function predictAbsa(text: string): Promise<AbsaResponse> {
  const res = await fetch(`${API_BASE}/absa/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
    throw new Error(err.detail ?? "Gagal menganalisis teks.");
  }
  return res.json();
}

// ── Evaluation API ────────────────────────────────────────────────────────────

export interface QueryMetrics {
  recall: number;
  ndcg:   number;
  hr:     number;
}

export interface PerQueryResult {
  query_id:  string;
  query:     string;
  metrics:   { "K=10": QueryMetrics; "K=20": QueryMetrics };
  retrieved: string[];
  relevant:  string[];
}

export interface AggregateMetrics {
  "Recall@K": number;
  "NDCG@K":   number;
  "HR@K":     number;
  n_queries:  number;
}

export interface EvaluationData {
  aggregate:     { "K=10": AggregateMetrics; "K=20": AggregateMetrics };
  per_query:     PerQueryResult[];
  total_queries: number;
  eval_source:   string;
}

export async function adminGetEvaluation(password: string): Promise<EvaluationData> {
  const res = await fetch(`${API_BASE}/admin/evaluation`, {
    headers: { "X-Admin-Password": password },
  });
  if (res.status === 401) throw new Error("Password salah.");
  if (!res.ok) throw new Error("Gagal memuat data evaluasi.");
  return res.json();
}

// ── NER API ───────────────────────────────────────────────────────────────────

export interface NerEntity {
  start: number;
  end: number;
  label: string;
  text: string;
}

export interface NerResponse {
  text: string;
  entities: NerEntity[];
}

export async function predictNer(text: string): Promise<NerResponse> {
  const res = await fetch(`${API_BASE}/ner/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
    throw new Error(err.detail ?? "Gagal mengekstraksi entitas.");
  }
  return res.json();
}

// ── Dashboard API ──────────────────────────────────────────────────────────────

export async function getDashboardMetrics(): Promise<any> {
  const res = await fetch(`${API_BASE}/dashboard/metrics`);
  if (!res.ok) throw new Error("Gagal mengambil metrik dashboard.");
  return res.json();
}

export async function batchPredictAbsa(texts: string[]): Promise<{results: AbsaResponse[]}> {
  const res = await fetch(`${API_BASE}/absa/batch-predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ texts }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
    throw new Error(err.detail ?? "Gagal memproses batch ABSA.");
  }
  return res.json();
}

