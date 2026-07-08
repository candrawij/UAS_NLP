"""
backend/services/recommender.py
Mandiri — tidak meng-import dari project SAGCN.
Hanya membaca file output (index.faiss, metadata.json, place_profiles.json).
"""
import json
import time
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from backend.config import (
    FAISS_INDEX_PATH, METADATA_PATH, PROFILES_PATH,
    EMBEDDING_MODEL, DEFAULT_K,
    RERANK_ALPHA, RERANK_BETA, RERANK_GAMMA,
)

# Peta keyword → aspek untuk deteksi aspek yang cocok dengan query
KEYWORD_MAP = {
    "pemandangan": ["pemandangan", "view", "indah", "gunung", "bintang", "alam", "lanskap"],
    "suasana":     ["sejuk", "tenang", "nyaman", "suasana", "dingin", "segar", "asri"],
    "akses jalan": ["akses", "jalan", "mobil", "motor", "mudah", "dekat", "jalur"],
    "fasilitas":   ["fasilitas", "toilet", "listrik", "mushola", "warung", "kamar", "lengkap"],
    "kebersihan":  ["bersih", "kebersihan", "kotor", "bau"],
    "keamanan":    ["aman", "keamanan", "jaga", "penjaga"],
    "harga":       ["murah", "harga", "tiket", "biaya", "terjangkau", "gratis", "ekonomis"],
    "kapasitas":   ["luas", "besar", "ramai", "sepi", "rombongan", "grup", "keluarga"],
    "owner ramah": ["ramah", "pengelola", "pemilik", "staff", "pelayanan", "friendly"],
    "kamar mandi": ["kamar mandi", "wc", "toilet", "mandi", "air"],
}

# Saran query berdasarkan aspek yang terdeteksi
ASPECT_SUGGESTIONS = {
    "pemandangan": [
        "tempat kemah dengan pemandangan gunung yang indah",
        "camping ground view alam terbuka dan bintang",
    ],
    "suasana": [
        "tempat kemah dengan suasana tenang dan sejuk",
        "kemah di hutan yang nyaman dan asri",
    ],
    "fasilitas": [
        "camping ground dengan fasilitas lengkap",
        "tempat kemah dengan toilet bersih dan mushola",
    ],
    "harga": [
        "tempat kemah murah dan terjangkau untuk backpacker",
        "camping ground dengan harga bersahabat",
    ],
    "akses jalan": [
        "kemah yang mudah dijangkau dengan mobil",
        "camping ground akses jalan bagus dan tidak terjal",
    ],
    "kapasitas": [
        "tempat kemah untuk rombongan keluarga besar",
        "camping ground yang luas dan tidak ramai",
    ],
}


class RecommenderService:
    """
    Singleton service — diinisialisasi sekali saat FastAPI startup.
    Membaca file dari project SAGCN via path yang dikonfigurasi di .env
    """

    def __init__(self):
        self._index    = None
        self._metadata = None
        self._profiles = None
        self._model    = None
        self._loaded   = False

    def load(self):
        """Load semua resource. Dipanggil saat FastAPI startup."""
        from backend.config import print_config
        print_config()

        print("\n[RecommenderService] Loading model dan index...")
        self._model = SentenceTransformer(EMBEDDING_MODEL)
        self._index = faiss.read_index(str(FAISS_INDEX_PATH))

        with open(METADATA_PATH, encoding="utf-8") as f:
            self._metadata = json.load(f)

        with open(PROFILES_PATH, encoding="utf-8") as f:
            profiles_list  = json.load(f)
            self._profiles = {p["nama_tempat"]: p for p in profiles_list}

        self._loaded = True
        print(f"[RecommenderService] [OK] Siap — {len(self._metadata)} tempat loaded.\n")

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    @property
    def total_places(self) -> int:
        return len(self._metadata) if self._metadata else 0

    def recommend(
        self, query: str, k: int = DEFAULT_K
    ) -> tuple[list[dict], float, list[str]]:
        """
        Cari tempat paling relevan untuk query.
        Returns: (results, duration_ms, suggested_queries)
        """
        t_start = time.perf_counter()

        q_emb = self._model.encode([query], normalize_embeddings=True)
        scores, indices = self._index.search(np.array(q_emb, dtype="float32"), k)

        results: list[dict] = []
        detected_aspects: set[str] = set()

        for rank, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx == -1:
                continue

            meta = self._metadata[idx]

            norm_rating = (meta.get("rating_rata2", 1) - 1) / 4
            log_ulasan  = np.log1p(meta.get("jumlah_ulasan", 0)) / np.log1p(500)
            final_score = (
                RERANK_ALPHA * float(score)
                + RERANK_BETA  * norm_rating
                + RERANK_GAMMA * log_ulasan
            )

            aspek_cocok = self._detect_matching_aspects(query, meta)
            detected_aspects.update(aspek_cocok)

            results.append({
                "rank":          rank + 1,
                "nama_tempat":   meta["nama_tempat"],
                "lokasi":        meta.get("lokasi", ""),
                "similarity":    round(float(score), 4),
                "final_score":   round(final_score, 4),
                "rating_rata2":  meta.get("rating_rata2", 0.0),
                "jumlah_ulasan": meta.get("jumlah_ulasan", 0),
                "gmaps_link":    meta.get("gmaps_link") or None,
                "photo_url":     meta.get("photo_url") or None,
                "aspek_cocok":   aspek_cocok,
                "price_min":     self._get_price_min(meta["nama_tempat"]),
            })

        # Sort ulang berdasarkan final_score
        results.sort(key=lambda x: x["final_score"], reverse=True)
        for i, r in enumerate(results):
            r["rank"] = i + 1

        # Generate suggested queries berdasarkan aspek yang terdeteksi
        suggested: list[str] = []
        for asp in list(detected_aspects)[:2]:
            if asp in ASPECT_SUGGESTIONS:
                suggested.extend(ASPECT_SUGGESTIONS[asp])
        # Deduplicate, max 3
        suggested = list(dict.fromkeys(suggested))[:3]

        duration_ms = (time.perf_counter() - t_start) * 1000
        return results, round(duration_ms, 2), suggested

    def get_all_places(self) -> list[dict]:
        """Kembalikan semua profil tempat."""
        return list(self._profiles.values()) if self._profiles else []

    def get_place_by_name(self, name: str) -> dict | None:
        """Cari satu tempat berdasarkan nama (case-insensitive)."""
        if not self._profiles:
            return None
        for k, v in self._profiles.items():
            if k.lower() == name.lower():
                return v
        return None

    def reload_profiles(self):
        """Reload profiles dari disk (dipanggil setelah admin CRUD)."""
        with open(PROFILES_PATH, encoding="utf-8") as f:
            profiles_list  = json.load(f)
            self._profiles = {p["nama_tempat"]: p for p in profiles_list}

    def _detect_matching_aspects(self, query: str, meta: dict) -> list[str]:
        """Kembalikan aspek dari profil tempat yang relevan dengan query."""
        query_lower  = query.lower()
        aspek_profil = meta.get("aspek_profil", {})
        return [
            aspek for aspek, keywords in KEYWORD_MAP.items()
            if aspek in aspek_profil
            and aspek_profil[aspek].get("frekuensi", 0) > 0
            and any(kw in query_lower for kw in keywords)
        ]

    def _get_price_min(self, nama_tempat: str) -> int | None:
        """Ambil harga biaya wajib minimum dari profil."""
        profile = self._profiles.get(nama_tempat) if self._profiles else None
        if not profile:
            return None
        wajib = [
            item["harga"] for item in profile.get("price_items", [])
            if item.get("kategori") == "biaya wajib"
        ]
        return min(wajib) if wajib else None


# Singleton instance — digunakan oleh semua router
recommender_service = RecommenderService()
