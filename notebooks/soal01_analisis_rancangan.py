# ============================================================
# SOAL 01: Analisis Masalah, Domain Data, dan Rancangan Sistem
# ============================================================
# Project  : UAS NLP — Kemah Finder (Sistem Rekomendasi Tempat Kemah)
# Domain   : Wisata Alam / Perkemahan Jawa Tengah & DIY
# Stack    : Next.js (Frontend) + FastAPI (Backend) + FAISS + SBERT
# Dataset  : corpus_master.csv (10.636 ulasan Google Maps)
# ============================================================

# %% [markdown]
# # SOAL 01 – Analisis Masalah, Domain Data & Rancangan Sistem
# ## Kemah Finder — Sistem Rekomendasi Tempat Kemah Berbasis NLP

# %% ── IMPORT ─────────────────────────────────────────────────────────────
import json
import warnings
import numpy as np
import pandas as pd
from pathlib import Path
from collections import Counter

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

warnings.filterwarnings('ignore')

BASE_DIR    = Path(__file__).resolve().parent.parent
CORPUS_PATH = BASE_DIR / 'data' / 'raw' / 'corpus_master.csv'
INFO_PATH   = BASE_DIR / 'data' / 'raw' / 'info_tempat.csv'

print('=' * 70)
print('  SOAL 01 — Analisis Masalah, Domain Data & Rancangan Sistem')
print('  Project: Kemah Finder (UAS NLP)')
print('=' * 70)

# %% [markdown]
# ---
# ## BAGIAN 1: Analisis Masalah

# %% ── 1A. LATAR BELAKANG ─────────────────────────────────────────────────
print('\n── [1A] LATAR BELAKANG & ANALISIS MASALAH ──────────────────────────')
print("""
PERMASALAHAN UTAMA:
  Calon wisatawan yang ingin berkemah di Jawa Tengah & DIY menghadapi kesulitan
  dalam menemukan lokasi perkemahan yang sesuai dengan preferensi spesifik mereka.
  Informasi yang tersebar di Google Maps tidak terstruktur dan sulit difilter
  berdasarkan aspek-aspek penting seperti suasana, fasilitas, akses jalan, dll.

SOLUSI YANG DIUSULKAN:
  Sistem Rekomendasi "Kemah Finder" berbasis NLP yang mampu:
  1. Memahami query bahasa alami pengguna (SBERT semantic search)
  2. Menganalisis sentimen per aspek (ABSA) dari ribuan ulasan pengunjung
  3. Mendeteksi entitas lokasi, fasilitas, harga dalam teks (NER)
  4. Menampilkan rekomendasi terstruktur melalui web app modern

CAKUPAN DOMAIN:
  • Wilayah    : Jawa Tengah & DIY (8 kabupaten/kota)
  • Tipe Tempat: Gunung, Bukit, Telaga, Pantai, Hutan (bisa berkemah)
  • Data       : Ulasan Google Maps berbahasa Indonesia
""")

# %% [markdown]
# ---
# ## BAGIAN 2: Eksplorasi Domain Data

# %% ── 2A. LOAD & OVERVIEW DATASET ───────────────────────────────────────
print('\n── [2A] OVERVIEW DATASET ────────────────────────────────────────────')
df = pd.read_csv(CORPUS_PATH, encoding='utf-8')
print(f'  File       : {CORPUS_PATH.name}')
print(f'  Total baris: {len(df):,}')
print(f'  Total kolom: {df.shape[1]}')
print(f'\n  Kolom tersedia:')
for col in df.columns:
    null_pct = df[col].isna().mean() * 100
    print(f'    • {col:<30} ({null_pct:.1f}% null)')

# %% ── 2B. STATISTIK TEMPAT & ULASAN ─────────────────────────────────────
print('\n── [2B] STATISTIK TEMPAT & ULASAN ──────────────────────────────────')
nama_col   = 'nama_tempat' if 'nama_tempat' in df.columns else 'Nama_Tempat'
rating_col = 'rating_ulasan' if 'rating_ulasan' in df.columns else 'Rating_Teks'
kab_col    = 'kabupaten' if 'kabupaten' in df.columns else 'Lokasi'
teks_col   = 'teks_mentah' if 'teks_mentah' in df.columns else 'Teks_Mentah'

n_tempat = df[nama_col].nunique()
n_kabupaten = df[kab_col].nunique() if kab_col in df.columns else 'N/A'
print(f'  Jumlah tempat unik   : {n_tempat}')
print(f'  Jumlah kabupaten/kota: {n_kabupaten}')
print(f'  Rata-rata ulasan/tempat: {len(df)/n_tempat:.1f}')
if rating_col in df.columns:
    df[rating_col] = pd.to_numeric(df[rating_col], errors='coerce')
    print(f'  Rata-rata rating     : {df[rating_col].mean():.2f}')
    print(f'  Distribusi rating:')
    for r, cnt in df[rating_col].value_counts().sort_index(ascending=False).items():
        bar = '█' * int(cnt / len(df) * 40)
        print(f'    {r}★  {bar}  ({cnt:,})')

# %% ── 2C. DISTRIBUSI PER KABUPATEN ───────────────────────────────────────
print('\n── [2C] DISTRIBUSI ULASAN PER KABUPATEN ─────────────────────────────')
if kab_col in df.columns:
    kab_dist = df[kab_col].value_counts()
    for kab, cnt in kab_dist.items():
        bar = '█' * int(cnt / kab_dist.max() * 30)
        print(f'  {str(kab):<25} {bar} ({cnt:,})')

# %% ── 2D. DISTRIBUSI PANJANG TEKS ────────────────────────────────────────
print('\n── [2D] DISTRIBUSI PANJANG ULASAN (KATA) ────────────────────────────')
if teks_col in df.columns:
    df['word_count'] = df[teks_col].dropna().apply(lambda x: len(str(x).split()))
    print(f'  Min  : {df["word_count"].min():.0f} kata')
    print(f'  Max  : {df["word_count"].max():.0f} kata')
    print(f'  Mean : {df["word_count"].mean():.1f} kata')
    print(f'  Med  : {df["word_count"].median():.1f} kata')

# %% ── 2E. INFO TEMPAT ────────────────────────────────────────────────────
print('\n── [2E] METADATA TEMPAT (info_tempat.csv) ───────────────────────────')
info = pd.read_csv(INFO_PATH, encoding='utf-8')
print(f'  Total metadata : {len(info)} tempat')
print(f'  Kolom tersedia :')
for col in info.columns[:8]:
    print(f'    • {col}')

# %% [markdown]
# ---
# ## BAGIAN 3: Rancangan Sistem & Arsitektur

# %% ── 3A. DIAGRAM ARSITEKTUR ─────────────────────────────────────────────
print('\n── [3A] ARSITEKTUR SISTEM (TEXT DIAGRAM) ────────────────────────────')
print("""
┌─────────────────────────────────────────────────────────────────┐
│                     KEMAH FINDER ARCHITECTURE                   │
│                                                                 │
│   USER BROWSER                                                  │
│   ┌─────────────────────────────────────────┐                  │
│   │         Frontend (Next.js 14)           │                  │
│   │  ┌──────────┐  ┌─────────┐  ┌────────┐ │                  │
│   │  │ /        │  │/results │  │ /absa  │ │                  │
│   │  │ (Search) │  │(Hasil)  │  │(ABSA)  │ │                  │
│   │  └────┬─────┘  └────┬────┘  └───┬────┘ │                  │
│   └────────│─────────────│───────────│──────┘                  │
│            │ HTTP/REST   │           │                          │
│   ┌────────▼─────────────▼───────────▼──────┐                  │
│   │         Backend (FastAPI)               │                  │
│   │  ┌────────────┐  ┌──────────────────┐  │                  │
│   │  │ /recommend │  │ /absa/predict    │  │                  │
│   │  │ /places    │  │ /absa/analyze    │  │                  │
│   │  └──────┬─────┘  └────────┬─────────┘  │                  │
│   └──────────│────────────────│─────────────┘                  │
│              │                │                                 │
│   ┌──────────▼──────┐  ┌──────▼──────────┐                    │
│   │   ML Pipeline   │  │  ABSA Pipeline  │                    │
│   │  ┌───────────┐  │  │  ┌───────────┐  │                    │
│   │  │   SBERT   │  │  │  │  TF-IDF   │  │                    │
│   │  │ (Embed)   │  │  │  │ + Logistic│  │                    │
│   │  ├───────────┤  │  │  │ Regression│  │                    │
│   │  │   FAISS   │  │  │  └───────────┘  │                    │
│   │  │ (Search)  │  │  │  absa_pipeline  │                    │
│   │  └───────────┘  │  │  .joblib        │                    │
│   └─────────────────┘  └─────────────────┘                    │
│              │                                                  │
│   ┌──────────▼──────────────────────────────┐                  │
│   │              DATA LAYER                 │                  │
│   │  corpus_master.csv → reviews_clean.csv  │                  │
│   │  reviews_tagged.csv → place_profiles    │                  │
│   │  FAISS index (embeddings/)              │                  │
│   └─────────────────────────────────────────┘                  │
└─────────────────────────────────────────────────────────────────┘
""")

# %% ── 3B. DATA PIPELINE ML ───────────────────────────────────────────────
print('\n── [3B] DATA PIPELINE ML ────────────────────────────────────────────')
print("""
  RAW DATA (Google Maps Scraping)
       │
       ▼
  [STEP 1] Preprocessing (src/preprocessing.py)
    • Cleaning: emoji, URL, encoding fix
    • Filter: ulasan < 10 kata dibuang
    • Normalisasi: slang → baku, casefolding
    • Output: reviews_clean.csv (5.729 ulasan)
       │
       ▼
  [STEP 2] ABSA Tagging (src/cps_prompt1.py + cps_prompt2.py)
    • LLM (Qwen2.5:3b via Ollama) per ulasan
    • Label: aspek_relevan + sentimen (positif/negatif/netral)
    • Output: reviews_tagged.csv (17.163 pasangan)
       │
       ▼
  [STEP 3] Profile Building (src/profile_builder.py)
    • Agregasi skor sentimen per aspek per tempat
    • Output: place_profiles.json (54 profil tempat)
       │
       ▼
  [STEP 4] Embedding (src/embedder.py)
    • SBERT: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
    • Index FAISS (IndexFlatIP) untuk semantic search
    • Output: data/embeddings/ (index.faiss, embeddings.npy, metadata.json)
       │
       ▼
  [STEP 5] Retrieval (src/retriever.py)
    • Encode query → FAISS similarity search
    • Post-filter berdasarkan skor aspek
    • Re-rank: skor SBERT × skor aspek sentimen
""")

# %% ── 3C. PEMETAAN MATERI NLP ────────────────────────────────────────────
print('\n── [3C] PEMETAAN MATERI NLP → FITUR SISTEM ──────────────────────────')
pemetaan = [
    ("Preprocessing Teks",      "Klaster A",  "Cleaning, normalisasi, tokenisasi ulasan Google Maps",        "src/preprocessing.py"),
    ("Regex & FSA",              "Klaster A",  "Ekstraksi aspek, validasi harga, deteksi entitas dengan RE",  "src/preprocessing.py"),
    ("Representasi Teks (TF-IDF)","Klaster B", "Fitur teks ABSA: TF-IDF (8k feat, bigram, sublinear_tf)",   "notebooks/soal03_*.py"),
    ("Cosine Similarity",        "Klaster D",  "FAISS IndexFlatIP (cosine) untuk semantic search query",     "src/retriever.py"),
    ("SBERT / Word Embedding",   "Klaster B",  "Encode query & ulasan menjadi dense vector 384-dim",         "src/embedder.py"),
    ("ABSA & Klasifikasi",       "Klaster C",  "LogReg+TF-IDF+One-Hot, 3 kelas, class_weight=balanced",      "notebooks/soal03_*.py"),
    ("NER & BIO Tagging",        "Klaster C",  "Deteksi entitas LOC/PROD/PRICE pada teks ulasan",            "src/ner_entity_extractor.py"),
    ("POS Tagging / HMM",        "Klaster C",  "Konsep POS tagging untuk NER berbasis sequence labeling",    "notebooks/soal04_*.py"),
    ("Edit Distance",            "Klaster D",  "Koreksi typo pada query pengguna sebelum embedding",          "notebooks/soal02_*.py"),
    ("Information Retrieval",    "Klaster D",  "Sistem retrieval end-to-end: query → embedding → FAISS → rank","src/retriever.py"),
]

header = f"  {'No':<3} {'Materi NLP':<28} {'Klaster':<12} {'Implementasi':<42} {'File'}"
print(header)
print('  ' + '-' * 110)
for i, (materi, klaster, impl, file) in enumerate(pemetaan, 1):
    print(f"  {i:<3} {materi:<28} {klaster:<12} {impl[:42]:<42} {file}")

print(f'\n  Total materi NLP terpetakan: {len(pemetaan)} (memenuhi syarat ≥ 6)')

# %% [markdown]
# ---
# ## BAGIAN 4: Visualisasi Data Distribusi

# %% ── 4A. PLOT DISTRIBUSI RATING & KABUPATEN ─────────────────────────────
print('\n── [4A] MEMBUAT VISUALISASI DISTRIBUSI DATA ─────────────────────────')
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle('Eksplorasi Domain Data — Kemah Finder', fontsize=14, fontweight='bold')

# Plot 1: Distribusi Rating
if rating_col in df.columns:
    rating_counts = df[rating_col].value_counts().sort_index()
    colors = ['#e74c3c','#e67e22','#f1c40f','#2ecc71','#27ae60']
    axes[0].bar(rating_counts.index, rating_counts.values, color=colors[:len(rating_counts)], edgecolor='white')
    axes[0].set_title('Distribusi Rating Ulasan', fontsize=12)
    axes[0].set_xlabel('Rating (Bintang)')
    axes[0].set_ylabel('Jumlah Ulasan')
    for i, (r, v) in enumerate(zip(rating_counts.index, rating_counts.values)):
        axes[0].text(r, v + 50, f'{v:,}', ha='center', fontsize=9)

# Plot 2: Distribusi per Kabupaten
if kab_col in df.columns:
    kab_counts = df[kab_col].value_counts().head(8)
    axes[1].barh(kab_counts.index, kab_counts.values, color='#3498db', edgecolor='white')
    axes[1].set_title('Distribusi Ulasan per Kabupaten/Kota', fontsize=12)
    axes[1].set_xlabel('Jumlah Ulasan')
    for i, v in enumerate(kab_counts.values):
        axes[1].text(v + 30, i, f'{v:,}', va='center', fontsize=9)

plt.tight_layout()
out_path = Path(__file__).parent / 'fig0_distribusi_data.png'
plt.savefig(out_path, dpi=150, bbox_inches='tight')
plt.close()
print(f'  Visualisasi disimpan: {out_path.name}')

# %% ── RINGKASAN AKHIR ─────────────────────────────────────────────────────
print('\n' + '=' * 70)
print('  RINGKASAN SOAL 01')
print('=' * 70)
print(f"""
  ✓ Dataset       : {len(df):,} ulasan, {df[nama_col].nunique()} tempat kemah
  ✓ Wilayah       : {n_kabupaten} kabupaten/kota (Jawa Tengah & DIY)
  ✓ Arsitektur    : Client-Server (Next.js + FastAPI + FAISS + SBERT)
  ✓ Materi NLP    : {len(pemetaan)} materi dipetakan ke fitur sistem
  ✓ Data Pipeline : 5 langkah (Preprocessing → Tagging → Profile → Embed → Retrieve)
""")
