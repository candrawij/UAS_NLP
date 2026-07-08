# ============================================================
# SOAL 05: Aplikasi UI/UX Final, Portofolio & Verifikasi
# ============================================================
# Project  : UAS NLP — Kemah Finder (Sistem Rekomendasi Tempat Kemah)
# Stack    : Next.js 14 (Frontend) + FastAPI (Backend) + FAISS + SBERT + ABSA + NER
# ============================================================

# %% [markdown]
# # SOAL 05 – Aplikasi UI/UX Final, Portofolio & Verifikasi
# ## Kemah Finder — Integrasi Penuh Sistem Rekomendasi Berbasis NLP

# %% ── IMPORT ─────────────────────────────────────────────────────────────
import sys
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

BASE_DIR   = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / 'src'))

print('=' * 70)
print('  SOAL 05 — Aplikasi UI/UX Final, Portofolio & Verifikasi')
print('  Project: Kemah Finder (UAS NLP)')
print('=' * 70)

# %% [markdown]
# ---
# ## BAGIAN 1: Inventaris Sistem & Teknologi

# %% ── 1A. STACK TEKNOLOGI ────────────────────────────────────────────────
print('\n── [1A] STACK TEKNOLOGI KEMAH FINDER ───────────────────────────────')
print("""
  ┌─────────────────────────────────────────────────────────────────────┐
  │  LAYER            │  TEKNOLOGI                │  DETAIL             │
  ├───────────────────┼───────────────────────────┼─────────────────────┤
  │  Frontend (UI)    │  Next.js 14 (App Router)  │  React + TypeScript │
  │  Styling          │  Tailwind CSS             │  Dark mode, modern  │
  │  Backend (API)    │  FastAPI + Uvicorn        │  Python 3.11+       │
  │  Semantic Search  │  SBERT + FAISS            │  MiniLM-L12-v2      │
  │  Sentiment (ABSA) │  TF-IDF + LogisticReg.   │  scikit-learn       │
  │  NER              │  Rule-Based Regex         │  Custom domain      │
  │  LLM Tagging      │  Qwen2.5:3b (Ollama)     │  Local inference    │
  │  Data             │  CSV + JSON + joblib      │  File-based         │
  └─────────────────────────────────────────────────────────────────────┘
""")

# %% ── 1B. INVENTARIS FILE PROYEK ─────────────────────────────────────────
print('\n── [1B] INVENTARIS FILE PROYEK ──────────────────────────────────────')
file_inventory = {
    'data/raw/corpus_master.csv':         'Dataset utama (10.636 ulasan Google Maps)',
    'data/raw/info_tempat.csv':           'Metadata 57 tempat kemah',
    'data/processed/reviews_clean.csv':   'Ulasan bersih setelah preprocessing (5.729)',
    'data/processed/reviews_tagged.csv':  'Ulasan hasil anotasi ABSA oleh LLM',
    'data/processed/aspek_final.json':    '8 aspek penilaian tempat kemah',
    'data/processed/place_profiles.json': 'Profil sentimen 54 tempat',
    'data/embeddings/':                   'FAISS index + numpy embeddings (SBERT)',
    'data/ner/ner_dataset.tsv':           'Dataset NER BIO (150 kalimat anotasi)',
    'data/ner/ner_entities.json':         'Skema entitas NER',
    'data/ner/ner_evaluation.json':       'Hasil evaluasi model NER',
    'models/absa_model.joblib':           'Model ABSA (TF-IDF + LogReg) terlatih',
    'models/ner_model.joblib':            'Model NER (RuleBasedNER) tersimpan',
    'src/preprocessing.py':              'Modul cleaning & preprocessing teks',
    'src/embedder.py':                    'Modul embedding SBERT + FAISS indexing',
    'src/retriever.py':                   'Modul semantic search + re-ranking',
    'src/ner_entity_extractor.py':        'Modul NER rule-based regex',
    'backend/main.py':                    'FastAPI entry point',
    'backend/routers/recommend.py':       'API endpoint /recommend',
    'backend/routers/absa.py':            'API endpoint /absa',
    'backend/services/absa_service.py':   'Service ABSA prediction',
    'frontend/src/app/page.tsx':          'Halaman utama (search UI)',
    'frontend/src/app/results/':          'Halaman hasil pencarian',
    'frontend/src/app/absa/':             'Halaman uji sentimen ABSA',
    'notebooks/soal01_analisis_rancangan.py':       'Analisis masalah & domain data',
    'notebooks/soal02_preprocessing_similarity.py': 'Preprocessing & similarity analysis',
    'notebooks/soal03_absa_modeling.py':            'ABSA modeling & evaluasi',
    'notebooks/soal04_ner_bio_tagging.py':          'NER BIO tagging & evaluasi',
    'notebooks/soal05_integrasi_uiux.py':           'Integrasi UI/UX (file ini)',
}

print(f'  Total file proyek: {len(file_inventory)}')
for fp, desc in file_inventory.items():
    exists = '✓' if (BASE_DIR / fp).exists() or (BASE_DIR / fp.rstrip('/')).is_dir() else '✗'
    print(f'  [{exists}] {fp:<45} → {desc}')

# %% [markdown]
# ---
# ## BAGIAN 2: Arsitektur API & Endpoint

# %% ── 2A. API ENDPOINTS ──────────────────────────────────────────────────
print('\n── [2A] DAFTAR API ENDPOINT FASTAPI ─────────────────────────────────')
print("""
  BASE URL: http://localhost:8000
  
  ┌──────────────────────────────┬────────┬──────────────────────────────────┐
  │ Endpoint                     │ Method │ Fungsi                           │
  ├──────────────────────────────┼────────┼──────────────────────────────────┤
  │ /api/health                  │ GET    │ Cek status server & model        │
  │ /api/recommend               │ POST   │ Semantic search & rekomendasi    │
  │ /api/places                  │ GET    │ Daftar semua tempat              │
  │ /api/places/{id}             │ GET    │ Detail tempat spesifik           │
  │ /api/absa/predict            │ POST   │ Prediksi sentimen per aspek      │
  │ /api/absa/analyze/{place}    │ GET    │ Profil aspek tempat kemah        │
  │ /api/admin/places            │ GET    │ Admin: manajemen data tempat     │
  │ /api/admin/places/{id}       │ PUT    │ Admin: update info tempat        │
  └──────────────────────────────┴────────┴──────────────────────────────────┘
  
  Contoh Request — /api/recommend:
  POST /api/recommend
  {
      "query": "tempat camping dengan pemandangan indah dan fasilitas lengkap",
      "top_k": 5,
      "min_aspek_scores": {"pemandangan": 0.7, "fasilitas": 0.6}
  }
  
  Contoh Response — /api/absa/predict:
  POST /api/absa/predict
  Body: {"text": "Toiletnya bersih banget, tapi akses jalannya rusak parah"}
  Response: [
      {"aspek": "kebersihan", "sentimen": "positif", "kata_kunci": ["bersih"]},
      {"aspek": "akses jalan", "sentimen": "negatif", "kata_kunci": ["rusak"]}
  ]
""")

# %% ── 2B. FRONTEND PAGES ─────────────────────────────────────────────────
print('\n── [2B] HALAMAN FRONTEND (NEXT.JS) ─────────────────────────────────')
pages = {
    '/ (Home)':           'Search bar utama + suggested queries + search history',
    '/results':           'Grid hasil rekomendasi + filter aspek + kartu tempat',
    '/place/[id]':        'Detail tempat: foto, aspek sentimen, ulasan',
    '/absa':              'Live ABSA tester: input teks → prediksi sentimen',
    '/catalog':           'Katalog semua tempat dengan sorting/filter',
    '/admin':             'Admin dashboard: edit info tempat',
    '/about':             'Tentang proyek & tim',
}
for page, desc in pages.items():
    print(f'  • {page:<20} → {desc}')

# %% [markdown]
# ---
# ## BAGIAN 3: Verifikasi Data & Model

# %% ── 3A. VERIFIKASI DATA ────────────────────────────────────────────────
print('\n── [3A] VERIFIKASI DATA TERSEDIA ────────────────────────────────────')
critical_files = [
    BASE_DIR / 'data/raw/corpus_master.csv',
    BASE_DIR / 'data/processed/reviews_clean.csv',
    BASE_DIR / 'data/processed/reviews_tagged.csv',
    BASE_DIR / 'data/ner/ner_dataset.tsv',
    BASE_DIR / 'models/absa_model.joblib',
    BASE_DIR / 'models/ner_model.joblib',
]
all_ok = True
for fp in critical_files:
    exists = fp.exists()
    size   = fp.stat().st_size if exists else 0
    status = f'✓ ({size/1024:.1f} KB)' if exists else '✗ MISSING'
    if not exists:
        all_ok = False
    print(f'  {status:<20} {fp.name}')

print(f'\n  Status keseluruhan: {"✓ SEMUA FILE TERSEDIA" if all_ok else "⚠ ADA FILE YANG KURANG"}')

# %% ── 3B. VERIFIKASI MODEL ABSA ─────────────────────────────────────────
print('\n── [3B] VERIFIKASI MODEL ABSA ───────────────────────────────────────')
import joblib
absa_path = BASE_DIR / 'models' / 'absa_model.joblib'
if absa_path.exists():
    pipeline = joblib.load(str(absa_path))
    test_df  = pd.DataFrame({'Text': ['Pemandangannya indah sekali'], 'Aspek': ['pemandangan']})
    pred     = pipeline.predict(test_df)[0]
    print(f'  Model loaded: ✓')
    print(f'  Test prediksi "Pemandangannya indah sekali" (aspek: pemandangan): {pred}')
else:
    print('  Model ABSA tidak ditemukan!')

# %% ── 3C. VERIFIKASI MODEL NER ───────────────────────────────────────────
print('\n── [3C] VERIFIKASI MODEL NER ────────────────────────────────────────')
ner_path = BASE_DIR / 'models' / 'ner_model.joblib'
if ner_path.exists():
    from ner_entity_extractor import RuleBasedNER
    ner = RuleBasedNER.load(ner_path)
    test_text = "Gunung Merbabu via Selo tiket Rp 25.000"
    entities = ner.predict(test_text)
    print(f'  Model loaded: ✓')
    print(f'  Test prediksi: "{test_text}"')
    for e in entities:
        print(f'    [{e["label"]}] "{e["text"]}"')
else:
    print('  Model NER tidak ditemukan — jalankan soal04 terlebih dahulu')

# %% [markdown]
# ---
# ## BAGIAN 4: Peta Integrasi NLP → UI

# %% ── 4A. FLOW INTEGRASI ─────────────────────────────────────────────────
print('\n── [4A] FLOW INTEGRASI NLP → UI ─────────────────────────────────────')
print("""
  User mengetik query:
  "tempat camping yang pemandangannya bagus dan toiletnya bersih"
        │
        ▼
  ┌─────────────────────────────────────────────────────────┐
  │ Frontend (Next.js) — SearchBar.tsx                      │
  │ → POST /api/recommend                                   │
  └─────────────────────────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────────────────────────┐
  │ Backend (FastAPI) — routers/recommend.py                │
  │  1. Encode query → SBERT vector (384-dim)              │
  │  2. FAISS search → top-50 kandidat                     │
  │  3. Post-filter: skor aspek dari place_profiles.json   │
  │  4. Re-rank: FAISS score × aspek score                 │
  │  5. Return top-5                                        │
  └─────────────────────────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────────────────────────┐
  │ Frontend — /results page (PlaceCard.tsx)                │
  │  • Nama tempat + foto + rating                         │
  │  • Progress bar sentimen per aspek (8 aspek)           │
  │  • Tombol "Lihat Detail" → /place/[id]                 │
  └─────────────────────────────────────────────────────────┘
  
  Fitur ABSA di /absa (AbsaTab):
  User input → /api/absa/predict → badge sentimen per aspek
  
  Fitur NER (backend): query parsing → deteksi intent lokasi
""")

# %% ── 4B. SUMMARY MATERI NLP TERINTEGRASIKAN ─────────────────────────────
print('\n── [4B] RINGKASAN MATERI NLP YANG TERINTEGRASIKAN ───────────────────')
integrasi = [
    ("Preprocessing",    "SOAL 02", "src/preprocessing.py",         "Cleaning ulasan sebelum indexing"),
    ("Regex / FSA",      "SOAL 02", "src/preprocessing.py",         "Ekstraksi aspek, validasi harga, entitas"),
    ("BoW / TF-IDF",     "SOAL 02", "notebooks/soal02_*.py",        "Representasi teks ulasan"),
    ("Cosine Similarity","SOAL 02", "src/retriever.py",             "FAISS IndexFlatIP semantic search"),
    ("SBERT Embedding",  "SOAL 02", "src/embedder.py",              "Dense vector 384-dim untuk retrieval"),
    ("ABSA Klasifikasi", "SOAL 03", "src/ner_entity_extractor.py",  "Sentimen aspek per ulasan (3 kelas)"),
    ("NER BIO Tagging",  "SOAL 04", "src/ner_entity_extractor.py",  "Deteksi LOC/PROD/PRICE/ORG/TIME"),
    ("POS/HMM Konsep",   "SOAL 04", "notebooks/soal04_*.py",        "Analisis sekuens token teoritis"),
    ("UI/UX Modern",     "SOAL 05", "frontend/",                    "Next.js + Tailwind, dark mode"),
    ("REST API",         "SOAL 05", "backend/",                     "FastAPI + Uvicorn, CORS enabled"),
]

print(f'  {"No":<3} {"Materi":<22} {"Soal":<9} {"File":<36} {"Fungsi"}')
print('  ' + '-' * 105)
for i, (materi, soal, file, fungsi) in enumerate(integrasi, 1):
    print(f'  {i:<3} {materi:<22} {soal:<9} {file:<36} {fungsi}')

print(f'\n  Total materi terintegrasikan: {len(integrasi)}')

# %% ── RINGKASAN AKHIR ─────────────────────────────────────────────────────
print('\n' + '=' * 70)
print('  RINGKASAN SOAL 05')
print('=' * 70)
print(f"""
  ✓ Frontend  : Next.js 14, 7 halaman, Tailwind CSS dark mode
  ✓ Backend   : FastAPI, 8 API endpoint, lifespan model loading
  ✓ Retrieval : SBERT + FAISS semantic search + aspek re-ranking
  ✓ ABSA      : TF-IDF + LogReg, 92.37% accuracy, 3 kelas sentimen
  ✓ NER       : Rule-Based Regex, 5 entitas domain kemah
  ✓ Dataset   : 10.636 ulasan → 5.729 bersih → 17.163 ABSA records
  ✓ Models    : absa_model.joblib + ner_model.joblib tersimpan
  ✓ Notebooks : 5 notebook per soal (soal01–05)
  
  CARA MENJALANKAN APLIKASI:
  
  1. Backend (FastAPI):
     cd "E:\\UAS_NLP"
     pip install -r requirements.txt
     uvicorn backend.main:app --reload --port 8000
  
  2. Frontend (Next.js):
     cd "E:\\UAS_NLP\\frontend"
     npm install
     npm run dev
     Buka: http://localhost:3000
  
  3. (Opsional) Ollama untuk LLM tagging:
     ollama serve
     ollama pull qwen2.5:3b
""")
