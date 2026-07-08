"""
Modul 4 — Embedder
===================
Encode teks_profil setiap tempat menggunakan Sentence-BERT multilingual,
normalisasi L2, dan bangun FAISS index untuk similarity search.

Output:
  - data/embeddings/index.faiss
  - data/embeddings/metadata.json
  - data/embeddings/embeddings.npy  (opsional backup)
"""

import json
import numpy as np
from pathlib import Path

# ── Path ──────────────────────────────────────────────────────────────────
BASE_DIR       = Path(__file__).resolve().parent.parent
PROFILES_PATH  = BASE_DIR / "data" / "processed" / "place_profiles.json"
OUTPUT_DIR     = BASE_DIR / "data" / "embeddings"
FAISS_PATH     = OUTPUT_DIR / "index.faiss"
METADATA_PATH  = OUTPUT_DIR / "metadata.json"
EMBED_NPY_PATH = OUTPUT_DIR / "embeddings.npy"

# Model embedding
EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


# ─────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────

def run_embedder(
    profiles_path:  Path = PROFILES_PATH,
    faiss_path:     Path = FAISS_PATH,
    metadata_path:  Path = METADATA_PATH,
    embed_npy_path: Path = EMBED_NPY_PATH,
    model_name:     str  = EMBEDDING_MODEL,
    save_npy:       bool = True,
    verbose:        bool = True,
) -> tuple:
    """
    Encode semua profil tempat dan bangun FAISS index.

    Returns:
        (index, metadata_list, embeddings_np)
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # ── Load profiles ─────────────────────────────────────────────────────
    with open(profiles_path, 'r', encoding='utf-8') as f:
        profiles = json.load(f)
    if verbose:
        print(f"[Embedder] Loaded {len(profiles)} profil tempat")

    # ── Load Sentence-BERT ────────────────────────────────────────────────
    if verbose:
        print(f"[Embedder] Loading model: {model_name} ...")
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(model_name)

    # ── Encode teks_profil ────────────────────────────────────────────────
    texts = [p['teks_profil'] for p in profiles]
    if verbose:
        print(f"[Embedder] Encoding {len(texts)} teks profil ...")
        for i, t in enumerate(texts[:3]):
            print(f"   [{i}] {t[:80]}...")

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,  # L2 normalization untuk cosine similarity
        batch_size=32,
        show_progress_bar=verbose,
    )
    embeddings = embeddings.astype(np.float32)
    if verbose:
        print(f"[Embedder] Embedding shape: {embeddings.shape}")  # (N, 384)

    # ── Build FAISS index ─────────────────────────────────────────────────
    if verbose:
        print("[Embedder] Membangun FAISS index ...")
    import faiss

    dim   = embeddings.shape[1]   # 384
    index = faiss.IndexFlatIP(dim)  # Inner product = cosine setelah L2 norm
    index.add(embeddings)
    if verbose:
        print(f"[Embedder] FAISS index: {index.ntotal} vektor, dim={dim}")

    # ── Simpan FAISS index ────────────────────────────────────────────────
    faiss.write_index(index, str(faiss_path))
    if verbose:
        print(f"[Embedder] FAISS index disimpan ke: {faiss_path}")

    # ── Simpan metadata ───────────────────────────────────────────────────
    metadata = [
        {
            "idx":           i,
            "nama_tempat":   p['nama_tempat'],
            "lokasi":        p['lokasi'],
            "rating_rata2":  p['rating_rata2'],
            "jumlah_ulasan": p['jumlah_ulasan'],
            "gmaps_link":    p.get('gmaps_link', ''),
            "photo_url":     p.get('photo_url', ''),
            "aspek_profil":  p['aspek_profil'],
            "teks_profil":   p['teks_profil'],
            "facilities":    p.get('facilities', []),
            "price_items":   p.get('price_items', []),
        }
        for i, p in enumerate(profiles)
    ]
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    if verbose:
        print(f"[Embedder] Metadata disimpan ke: {metadata_path}")

    # ── Simpan embedding numpy (opsional backup) ──────────────────────────
    if save_npy:
        np.save(str(embed_npy_path), embeddings)
        if verbose:
            print(f"[Embedder] Embeddings backup disimpan ke: {embed_npy_path}")

    if verbose:
        print(f"\n✅ Embedding selesai! {len(profiles)} tempat diindeks.")

    return index, metadata, embeddings


# ─────────────────────────────────────────────────────────────────────────
# Load Utilities (digunakan oleh retriever.py)
# ─────────────────────────────────────────────────────────────────────────

def load_index_and_metadata(
    faiss_path:    Path = FAISS_PATH,
    metadata_path: Path = METADATA_PATH,
    model_name:    str  = EMBEDDING_MODEL,
):
    """
    Load FAISS index, metadata, dan Sentence-BERT model untuk retrieval.

    Returns:
        (index, metadata_list, model)
    """
    import faiss
    from sentence_transformers import SentenceTransformer

    if not faiss_path.exists():
        raise FileNotFoundError(
            f"FAISS index tidak ditemukan: {faiss_path}\n"
            "Jalankan: python run_pipeline.py --step embed"
        )
    if not metadata_path.exists():
        raise FileNotFoundError(
            f"Metadata tidak ditemukan: {metadata_path}\n"
            "Jalankan: python run_pipeline.py --step embed"
        )

    index    = faiss.read_index(str(faiss_path))
    with open(metadata_path, 'r', encoding='utf-8') as f:
        metadata = json.load(f)
    model = SentenceTransformer(model_name)

    return index, metadata, model


# ─────────────────────────────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    run_embedder()
