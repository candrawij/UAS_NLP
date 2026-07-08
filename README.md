# README — Project UAS NLP: Kemah Finder

# Kemah Finder — Sistem Rekomendasi Tempat Kemah Berbasis NLP

**Mata Kuliah:** Pemrosesan Bahasa Alami (NLP)  
**Project:** Sistem Rekomendasi Tempat Kemah Jawa Tengah & DIY  
**Stack:** Next.js 14 + FastAPI + FAISS + SBERT + ABSA + NER  

---

## Deskripsi Proyek

Kemah Finder adalah aplikasi web berbasis NLP yang membantu pengguna menemukan tempat berkemah terbaik di Jawa Tengah dan DIY. Sistem ini memanfaatkan berbagai teknik NLP modern:

- **Semantic Search** — SBERT + FAISS untuk pencarian berbasis makna, bukan kata kunci
- **ABSA** — Aspect-Based Sentiment Analysis per aspek (pemandangan, fasilitas, akses, dll.)
- **NER** — Named Entity Recognition untuk deteksi lokasi, harga, dan fasilitas dari teks
- **Preprocessing** — Pipeline cleaning bahasa Indonesia (slang, typo, emoji)

---

## Struktur Folder

```
UAS_NLP/
├── data/
│   ├── raw/              ← Dataset mentah (corpus_master.csv, info_tempat.csv)
│   ├── processed/        ← Data hasil preprocessing & tagging ABSA
│   ├── embeddings/       ← FAISS index & numpy embeddings
│   └── ner/              ← Dataset BIO & evaluasi NER
├── notebooks/            ← Notebook eksperimen per soal (soal01–soal05)
├── src/                  ← Modul ML utama
├── backend/              ← FastAPI backend
├── frontend/             ← Next.js frontend
├── models/               ← Model tersimpan (.joblib)
├── evaluation/           ← Ground truth & hasil evaluasi retrieval
├── proof/                ← Screenshot UI
└── requirements.txt
```

---

## Cara Menjalankan

### 1. Backend (FastAPI)
```bash
# Di folder UAS_NLP
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```
API tersedia di: `http://localhost:8000`  
Dokumentasi Swagger: `http://localhost:8000/docs`

### 2. Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```
Aplikasi tersedia di: `http://localhost:3000`

### 3. Menjalankan Notebook
```bash
# Soal 01
python notebooks/soal01_analisis_rancangan.py

# Soal 02
python notebooks/soal02_preprocessing_similarity.py

# Soal 03 (ABSA)
python notebooks/soal03_absa_modeling.py

# Soal 04 (NER) — generate dataset + train + evaluasi
python data/ner/generate_ner_dataset.py
python notebooks/soal04_ner_bio_tagging.py

# Soal 05 (Integrasi)
python notebooks/soal05_integrasi_uiux.py
```

---

## Dataset

| File | Deskripsi | Ukuran |
|---|---|---|
| `data/raw/corpus_master.csv` | Ulasan Google Maps tempat kemah (10 tempat) | 1.767 baris |
| `data/raw/info_tempat.csv` | Metadata 57 tempat kemah | 57 baris |
| `data/processed/reviews_clean.csv` | Ulasan setelah preprocessing | 1.767 baris |
| `data/processed/reviews_tagged.csv` | Hasil anotasi ABSA (aspek + sentimen) | 1.767 baris |
| `data/ner/ner_dataset.tsv` | Dataset BIO NER (anotasi manual 6 entitas) | 77 kalimat |
| `data/absa_dataset.csv` | Salinan ulasan teranotasi untuk pengumpulan | 1.767 baris |
| `data/ner_bio_dataset.tsv` | Salinan dataset BIO untuk pengumpulan | 77 kalimat |

---

## Model

| File | Deskripsi |
|---|---|
| `models/absa_model.joblib` | TF-IDF + Logistic Regression (Accuracy 97.39%, Macro F1 89.00%) |
| `models/ner_model.joblib` | Rule-Based NER Regex (6 tipe entitas, Token Accuracy 79.86%) |

---

## Pemetaan Soal UAS

| Soal | Topik | Notebook / Script | Status |
|---|---|---|---|
| SOAL 01 | Analisis Masalah & Rancangan Sistem | `soal01_analisis_rancangan.py` | ✅ Terpenuhi |
| SOAL 02 | Preprocessing, Regex, Representasi, Similarity | `soal02_preprocessing_similarity.py` | ✅ Terpenuhi |
| SOAL 03 | ABSA Modeling & Evaluasi | `soal03_absa_modeling.py` / `src/train_absa.py` | ✅ Terpenuhi |
| SOAL 04 | NER, BIO Tagging, POS/HMM | `soal04_ner_bio_tagging.py` / `src/train_ner.py` | ✅ Terpenuhi |
| SOAL 05 | Aplikasi UI/UX Final & Verifikasi | `soal05_integrasi_uiux.py` | ✅ Terpenuhi |

---

## API Endpoints

| Endpoint | Method | Fungsi |
|---|---|---|
| `/api/health` | GET | Status server |
| `/api/recommend` | POST | Rekomendasi tempat (semantic search) |
| `/api/places` | GET | Daftar semua tempat |
| `/api/places/{name}` | GET | Detail profil tempat kemah |
| `/api/absa/predict` | POST | Prediksi sentimen ABSA teks tunggal |
| `/api/absa/batch-predict` | POST | Prediksi sentimen ABSA massal (batch) |
| `/api/absa/analyze/{place}` | GET | Profil aspek teragregasi per tempat |
| `/api/ner/predict` | POST | Ekstraksi entitas NER pada input teks |
| `/api/dashboard/metrics` | GET | Mengambil metrik performa model ABSA & NER |
| `/api/admin/places` | GET/POST | Manajemen data tempat oleh admin |
| `/api/admin/places/{id}` | PUT/DELETE | Update/hapus data tempat oleh admin |

