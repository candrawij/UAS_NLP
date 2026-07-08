"""
Modul 5–7 — Retriever
======================
Pipeline retrieval lengkap:
  - Modul 5: Encode query dengan Sentence-BERT
  - Modul 6: Similarity search via FAISS
  - Modul 7: Reranking (similarity + rating + log_ulasan)

Juga includes detect_matching_aspects() untuk penjelasan hasil.
"""

import json
import numpy as np
from pathlib import Path
from typing import Optional

# ── Path ──────────────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).resolve().parent.parent
FAISS_PATH    = BASE_DIR / "data" / "embeddings" / "index.faiss"
METADATA_PATH = BASE_DIR / "data" / "embeddings" / "metadata.json"

# ── Kata kunci aspek untuk detect_matching_aspects ────────────────────────
ASPEK_KEYWORDS = {
    "suasana":     ["tenang", "nyaman", "asri", "sejuk", "dingin", "segar", "syahdu", "damai",
                    "sunyi", "sepi", "ramai", "healing", "slow", "santai", "atmosfer", "suasana"],
    "pemandangan": ["pemandangan", "view", "indah", "cantik", "gunung", "bukit", "danau",
                    "telaga", "sunrise", "sunset", "bintang", "milky", "alam", "landscape",
                    "panorama", "kabut", "hijau", "alam terbuka"],
    "akses jalan": ["jalan", "akses", "jalur", "medan", "tanjakan", "licin", "rusak",
                    "jauh", "dekat", "mudah", "sulit", "naik", "menanjak", "ekstrim"],
    "fasilitas":   ["fasilitas", "toilet", "wc", "kamar mandi", "air", "listrik", "warung",
                    "mushola", "masjid", "parkir", "tenda", "kompor", "stop kontak", "wifi"],
    "kebersihan":  ["bersih", "kotor", "sampah", "kebersihan", "kumuh", "terawat", "jorok"],
    "keamanan":    ["aman", "keamanan", "bahaya", "berbahaya", "penjagaan", "selamat"],
    "harga":       ["harga", "tiket", "biaya", "mahal", "murah", "terjangkau", "worth",
                    "bayar", "gratis", "ekonomis", "hemat", "budget"],
    "kapasitas":   ["luas", "sempit", "kapasitas", "penuh", "padat", "slot", "area"],
}


# ─────────────────────────────────────────────────────────────────────────
# Singleton untuk model & index
# ─────────────────────────────────────────────────────────────────────────

_model    = None
_index    = None
_metadata = None


def _load_resources():
    """Load FAISS index, metadata, dan model (lazy loading, singleton)."""
    global _model, _index, _metadata
    if _model is None or _index is None or _metadata is None:
        from embedder import load_index_and_metadata
        _index, _metadata, _model = load_index_and_metadata(FAISS_PATH, METADATA_PATH)
    return _index, _metadata, _model


# ─────────────────────────────────────────────────────────────────────────
# Detect Matching Aspects
# ─────────────────────────────────────────────────────────────────────────

def detect_matching_aspects(query: str, aspek_profil: dict) -> list:
    """
    Deteksi aspek dalam query yang juga kuat di profil tempat.

    Args:
        query:        Query teks bebas pengguna
        aspek_profil: Dict aspek profil tempat

    Returns:
        List of dict: [{"aspek": ..., "skor_aspek": ..., "match_query": True/False}]
    """
    query_lower = query.lower()
    matched = []

    for aspek, keywords in ASPEK_KEYWORDS.items():
        # Cek apakah aspek disebut dalam query
        query_mentions = any(kw in query_lower for kw in keywords)

        # Data dari profil
        profil_data = aspek_profil.get(aspek, {})
        freq        = profil_data.get('frekuensi', 0)
        skor        = profil_data.get('skor', 0.0)

        # Masukkan jika disebutkan di query ATAU kuat di profil (frekuensi tinggi + skor bagus)
        if query_mentions or (freq >= 5 and skor >= 0.7):
            matched.append({
                "aspek":       aspek,
                "skor_aspek":  skor,
                "frekuensi":   freq,
                "match_query": query_mentions,
            })

    # Urutkan: query match dulu, lalu frekuensi
    matched.sort(key=lambda x: (-int(x['match_query']), -x['frekuensi']))
    return matched[:5]  # Max 5 aspek yang ditampilkan


# ─────────────────────────────────────────────────────────────────────────
# Retrieve Function
# ─────────────────────────────────────────────────────────────────────────

def retrieve(
    query:  str,
    k:      int   = 10,
    alpha:  float = 0.7,  # bobot cosine similarity
    beta:   float = 0.2,  # bobot rating rata-rata
    gamma:  float = 0.1,  # bobot log(jumlah_ulasan)
    min_rating:    Optional[float] = None,
    filter_lokasi: Optional[str]   = None,
    min_aspek_scores: Optional[dict] = None,
) -> list:
    """
    Retrieve top-K tempat kemah yang paling relevan dengan query.

    Args:
        query:         Teks query bebas dari pengguna
        k:             Jumlah hasil yang diambil
        alpha:         Bobot cosine similarity (default: 0.7)
        beta:          Bobot normalized rating (default: 0.2)
        gamma:         Bobot log normalized ulasan (default: 0.1)
        min_rating:    Filter minimum rating (opsional)
        filter_lokasi: Filter berdasarkan lokasi/provinsi (opsional)
        min_aspek_scores: Filter skor aspek minimum (opsional)

    Returns:
        List of dict hasil retrieval, diurutkan berdasarkan final_score.
    """
    index, metadata, model = _load_resources()

    # ── Modul 5: Encode query ─────────────────────────────────────────────
    q_emb = model.encode([query], normalize_embeddings=True).astype(np.float32)

    # ── Modul 6: Similarity Search ────────────────────────────────────────
    # Ambil lebih banyak untuk filtering
    k_search = min(len(metadata), max(k * 4, 30))
    scores, indices = index.search(q_emb, k_search)

    # ── Modul 7: Reranking ────────────────────────────────────────────────
    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(metadata):
            continue

        meta = metadata[idx]

        # Filter rating minimum
        if min_rating is not None and meta['rating_rata2'] < min_rating:
            continue

        # Filter lokasi
        if filter_lokasi:
            if filter_lokasi.lower() not in meta['lokasi'].lower():
                continue

        # Filter skor aspek minimum
        if min_aspek_scores:
            skip_place = False
            for asp, min_s in min_aspek_scores.items():
                if min_s > 0.0:
                    asp_data = meta.get('aspek_profil', {}).get(asp, {})
                    skor_asp = asp_data.get('skor', 0.0)
                    if skor_asp < min_s:
                        skip_place = True
                        break
            if skip_place:
                continue

        # Normalisasi komponen reranking
        norm_rating = (meta['rating_rata2'] - 1) / 4          # skala 0–1
        log_ulasan  = (
            np.log1p(meta['jumlah_ulasan']) /
            np.log1p(500)                                       # normalisasi vs 500 ulasan
        )

        final_score = (
            alpha * float(score) +
            beta  * norm_rating  +
            gamma * float(log_ulasan)
        )

        # Deteksi aspek cocok
        aspek_cocok = detect_matching_aspects(query, meta['aspek_profil'])

        results.append({
            "rank":           0,  # diisi setelah sort
            "nama_tempat":    meta['nama_tempat'],
            "lokasi":         meta['lokasi'],
            "similarity":     round(float(score), 4),
            "final_score":    round(float(final_score), 4),
            "rating_rata2":   meta['rating_rata2'],
            "jumlah_ulasan":  meta['jumlah_ulasan'],
            "gmaps_link":     meta.get('gmaps_link', ''),
            "photo_url":      meta.get('photo_url', ''),
            "aspek_cocok":    aspek_cocok,
            "aspek_profil":   meta['aspek_profil'],
            "teks_profil":    meta.get('teks_profil', ''),
            "facilities":     meta.get('facilities', []),
            "price_items":    meta.get('price_items', []),
        })

    # Sort berdasarkan final_score
    results.sort(key=lambda x: x['final_score'], reverse=True)

    # Assign rank dan batasi ke top-K
    results = results[:k]
    for i, r in enumerate(results):
        r['rank'] = i + 1

    return results


# ─────────────────────────────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────────────────────────────

def format_result(result: dict, show_detail: bool = True) -> str:
    """Format satu hasil retrieval untuk ditampilkan di CLI."""
    lines = [
        f"#{result['rank']}  {result['nama_tempat']}",
        f"    📍 {result['lokasi']}",
        f"    ⭐ Rating: {result['rating_rata2']:.2f} ({result['jumlah_ulasan']} ulasan)",
        f"    📊 Score: {result['final_score']:.4f} (sim={result['similarity']:.4f})",
    ]
    if result['aspek_cocok']:
        aspek_str = " | ".join(
            f"{a['aspek']} (skor: {a['skor_aspek']:.2f})"
            for a in result['aspek_cocok'] if a['match_query']
        )
        if aspek_str:
            lines.append(f"    🎯 Aspek cocok: {aspek_str}")
    if result['gmaps_link']:
        lines.append(f"    🗺️  {result['gmaps_link']}")
    if show_detail and result['teks_profil']:
        lines.append(f"    📝 {result['teks_profil'][:120]}...")
    return "\n".join(lines)


if __name__ == '__main__':
    import argparse, sys

    parser = argparse.ArgumentParser(description="Retrieval Tempat Kemah")
    parser.add_argument('query', nargs='?', help="Query teks bebas")
    parser.add_argument('-k', type=int, default=10, help="Jumlah hasil (default: 10)")
    parser.add_argument('--min-rating', type=float, default=None,
                        help="Minimum rating (misal: 4.0)")
    parser.add_argument('--lokasi', type=str, default=None,
                        help="Filter lokasi (misal: DIY)")
    args = parser.parse_args()

    if not args.query:
        print("Contoh penggunaan:")
        print("  python retriever.py \"tempat kemah dengan pemandangan gunung\"")
        print("  python retriever.py \"camping murah fasilitas lengkap\" -k 5")
        sys.exit(0)

    print(f"\n🔍 Query: {args.query}")
    print(f"   Top-{args.k} hasil\n{'='*60}")

    results = retrieve(
        args.query,
        k=args.k,
        min_rating=args.min_rating,
        filter_lokasi=args.lokasi,
    )

    if not results:
        print("Tidak ada hasil yang ditemukan.")
    else:
        for r in results:
            print(format_result(r))
            print()
