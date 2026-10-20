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

Proyek **Kemah Finder** disusun dengan struktur modular yang memisahkan antara data pipeline, backend service, frontend application, dan eksperimen akademik. Berikut adalah peta struktur folder proyek:

```text
UAS_NLP/
├── backend/                  ← REST API Backend menggunakan FastAPI
│   ├── config.py             ← Pengaturan konfigurasi & environment variables
│   ├── main.py               ← Entrypoint aplikasi FastAPI & CORS
│   ├── models.py             ← Validasi skema Request & Response (Pydantic)
│   ├── requirements.txt      ← Dependensi khusus Backend
│   ├── routers/              ← Endpoint API Controller per kategori
│   │   ├── absa.py           ← Endpoint deteksi aspek & sentimen ulasan
│   │   ├── admin.py          ← Endpoint manajemen CRUD lokasi wisata (Admin)
│   │   ├── dashboard.py      ← Endpoint penarikan metrik evaluasi model
│   │   ├── ner.py            ← Endpoint ekstraksi entitas NER dari teks
│   │   ├── places.py         ← Endpoint query data tempat kemah
│   │   └── recommend.py      ← Endpoint Semantic Search berbasis SBERT
│   └── services/             ← Logika bisnis inti backend
│       ├── absa_service.py   ← Model inference ABSA menggunakan Logistic Regression
│       ├── ner_service.py    ← Model inference NER berbasis pattern-matching
│       ├── place_service.py  ← Logika pengelolaan data profil tempat
│       └── recommender.py    ← Pencarian semantik menggunakan FAISS & SBERT
├── data/                     ← Penyimpanan dataset, data terproses, dan indeks
│   ├── absa_dataset.csv      ← Dataset ulasan untuk training ABSA (1.767 ulasan)
│   ├── data_dictionary.md    ← Dokumentasi kamus data skema ulasan & tempat
│   ├── ner_bio_dataset.tsv   ← Dataset anotasi BIO NER format TSV untuk evaluasi
│   ├── embeddings/           ← Hasil vektorisasi deskripsi & indeks pencarian
│   │   ├── embeddings.npy    ← Vektor ulasan hasil pemodelan SBERT
│   │   ├── index.faiss       ← Indeks pencarian FAISS untuk pencarian cepat
│   │   └── metadata.json     ← Pemetaan indeks FAISS ke profil tempat
│   ├── ner/                  ← Utilitas pembangun dataset NER
│   │   ├── generate_ner_dataset.py ← Skrip otomatisasi anotasi tag BIO
│   │   ├── ner_dataset.tsv   ← Dataset ulasan teranotasi format BIO
│   │   ├── ner_entities.json ← Daftar entitas kamus NER
│   │   └── ner_evaluation.json ← Hasil evaluasi token-level model NER
│   ├── processed/            ← Data hasil pembersihan dan anotasi
│   │   ├── absa_evaluation.json  ← Laporan metrik evaluasi klasifikasi ABSA
│   │   ├── absa_pipeline.joblib  ← Serialized pipeline ML untuk ABSA
│   │   ├── aspek_final.json      ← Daftar aspek akhir yang digunakan
│   │   ├── place_profiles.json   ← Agregasi ulasan per aspek untuk profil tempat
│   │   ├── reviews_clean.csv     ← Ulasan bersih setelah preprocessing
│   │   ├── reviews_tagged.csv    ← Ulasan berlabel aspek & sentimen
│   │   └── tagging_cache.json    ← Cache anotasi LLM untuk efisiensi
│   └── raw/                  ← Dataset orisinal belum diproses
│       ├── corpus_master.csv ← Kumpulan ulasan asli Google Maps (10 tempat)
│       └── info_tempat.csv   ← Metadata profil lengkap 57 lokasi tempat kemah
├── demo/                     ← Dokumentasi video demo aplikasi
│   └── video_demo_link.txt   ← Berkas berisi tautan YouTube video demo aplikasi
├── evaluation/               ← Data uji untuk evaluasi search engine
│   ├── ground_truth.json     ← Dataset pencarian relevan buatan pakar
│   └── results.json          ← Hasil metrik evaluasi pencarian (NDCG, MRR, P, R)
├── frontend/                 ← Interface Web Aplikasi (Next.js 14 App Router)
│   ├── src/
│   │   ├── app/              ← Routing & Halaman Utama Dashboard (Svelte-like UI)
│   │   ├── components/       ← Komponen UI reusable (Table, Graph, SearchBar)
│   │   └── lib/              ← Client services untuk komunikasi dengan API Backend
├── models/                   ← Menyimpan file serialized model hasil training
│   ├── absa_model.joblib     ← Model Klasifikasi ABSA (TF-IDF + Logistic Regression)
│   └── ner_model.joblib      ← Model NER Rule-Based Regex & Pattern
├── notebooks/                ← Skrip Jupyter/Notebook eksekusi terurut (Soal UAS)
│   ├── soal01_analisis_rancangan.py      ← Implementasi Soal 1 (Rancangan Sistem)
│   ├── soal02_preprocessing_similarity.py ← Implementasi Soal 2 (MED & Cosine Similarity)
│   ├── soal03_absa_modeling.py           ← Implementasi Soal 3 (Analisis Sentimen ABSA)
│   ├── soal04_ner_bio_tagging.py          ← Implementasi Soal 4 (Ekstraksi Entitas & BIO)
│   └── soal05_integrasi_uiux.py          ← Implementasi Soal 5 (Integrasi API & Verifikasi)
├── presentation/             ← File pendukung presentasi
│   └── presentasi_uas_absa_ner.pdf       ← Slide presentasi proyek UAS
├── proof/                    ← Log eksekusi & screenshot bukti kerja
│   ├── *.png                 ← Screenshot tampilan UI Frontend & Dashboard
│   └── log_soal*.txt         ← Output eksekusi konsol untuk pembuktian run
├── reports/                  ← Hasil visualisasi grafik dan dokumen laporan
│   ├── Dokumen rancangan.pdf ← Dokumen perancangan sistem awal
│   ├── laporan_uas_absa_ner.pdf ← Laporan akademis formal UAS NLP lengkap
│   ├── classification_report.md  ← Hasil evaluasi performa model ABSA
│   ├── error_analysis.md        ← Analisis kesalahan prediksi model
│   └── fig*.png                 ← Plot grafik distribusi, heatmap cosine, & metrik model
├── src/                      ← Pipeline Python modular untuk pemrosesan ML
│   ├── cps_prompt1.py        ← Anotasi aspek ulasan menggunakan LLM Prompting
│   ├── cps_prompt2.py        ← Anotasi sentimen ulasan menggunakan LLM Prompting
│   ├── embedder.py           ← Ekstraksi representasi semantik SBERT & FAISS indexing
│   ├── evaluator.py          ← Penghitung metrik IR (NDCG@K, MRR@K, Map@K)
│   ├── ner_entity_extractor.py ← Mesin pencocokan pola regex untuk entitas NER
│   ├── ollama_client.py      ← Client penghubung LLM lokal (Ollama)
│   ├── predict.py            ← CLI interface uji coba inferensi ABSA & NER langsung
│   ├── preprocessing.py      ← Pipeline pembersihan ulasan bahasa Indonesia
│   ├── profile_builder.py    ← Penyusun profil sentimen tempat berkemah
│   ├── retriever.py          ← Logika pencarian kedekatan kosinus dengan FAISS
│   ├── train_absa.py         ← Pelatihan model ML Klasifikasi ABSA & evaluasinya
│   ├── train_ner.py          ← Pembuatan & pengujian model NER token-level
│   └── utils.py              ← Utilitas helper penunjang
├── requirements.txt          ← Daftar library utama Python
├── .env.example              ← Templat variabel lingkungan (.env)
└── .gitignore                ← Pengabaian pelacakan Git
```

### Deskripsi Direktori Utama

1. **[backend/](file:///d:/.Candra/Project/UAS_NLP/backend)**
   Menyediakan REST API menggunakan FastAPI untuk melayani request dari frontend. Semua endpoint terpisah secara modular dalam folder `routers/` (misalnya [absa.py](file:///d:/.Candra/Project/UAS_NLP/backend/routers/absa.py), [ner.py](file:///d:/.Candra/Project/UAS_NLP/backend/routers/ner.py), [recommend.py](file:///d:/.Candra/Project/UAS_NLP/backend/routers/recommend.py)) dan dilayani oleh services pendukung di folder `services/`.
   
2. **[data/](file:///d:/.Candra/Project/UAS_NLP/data)**
   Tempat penyimpanan data mentah ([raw/](file:///d:/.Candra/Project/UAS_NLP/data/raw)), data hasil pembersihan ([processed/](file:///d:/.Candra/Project/UAS_NLP/data/processed)), model indeks pencarian ([embeddings/](file:///d:/.Candra/Project/UAS_NLP/data/embeddings)), serta data anotasi manual BIO untuk model pengenal entitas ([ner/](file:///d:/.Candra/Project/UAS_NLP/data/ner)).
   
3. **[src/](file:///d:/.Candra/Project/UAS_NLP/src)**
   Berisi paket kode pemrograman Python utama untuk keseluruhan pipeline data, mulai dari pembersihan teks ([preprocessing.py](file:///d:/.Candra/Project/UAS_NLP/src/preprocessing.py)), pelatihan model klasifikasi ([train_absa.py](file:///d:/.Candra/Project/UAS_NLP/src/train_absa.py)), ekstraksi entitas ([train_ner.py](file:///d:/.Candra/Project/UAS_NLP/src/train_ner.py)), hingga penarikan kemiripan teks semantik ([retriever.py](file:///d:/.Candra/Project/UAS_NLP/src/retriever.py)).

4. **[notebooks/](file:///d:/.Candra/Project/UAS_NLP/notebooks)**
   Berisi kumpulan modul Python eksperimen yang dinamai terurut sesuai dengan nomor soal UAS (Soal 01 - Soal 05) sebagai bukti penyelesaian sistematis dan run-through bertahap per soal.

5. **[reports/](file:///d:/.Candra/Project/UAS_NLP/reports)**
   Menyimpan dokumen resmi seperti [laporan_uas_absa_ner.pdf](file:///d:/.Candra/Project/UAS_NLP/reports/laporan_uas_absa_ner.pdf) dan grafik-grafik analisis hasil performa model (distribusi token, heatmap kemiripan, confusion matrix, dsb.) yang diekspor selama proses riset.

6. **[frontend/](file:///d:/.Candra/Project/UAS_NLP/frontend)**
   Aplikasi visual interaktif (UI/UX) berbasis Next.js. Dirancang untuk memudahkan end-user dan administrator berinteraksi dengan API backend secara modern dan responsif.

---

## Panduan Instalasi & Cara Menjalankan

### 1. Prasyarat Sistem
* Python 3.10+
* Node.js 18+
* npm 9+

### 2. Langkah Setup Awal & Instalasi
1. **Salin Environment Variables**:
   ```bash
   copy .env.example .env
   ```
   Buka berkas `.env` dan pastikan `SAGCN_ROOT` mengarah ke folder proyek Anda (contoh: `SAGCN_ROOT=E:/UAS_NLP`).

2. **Instalasi Backend**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Instalasi Frontend**:
   ```bash
   cd frontend
   npm install
   cd ..
   ```

### 3. Menjalankan Aplikasi
* **Jalankan Backend (FastAPI)**:
  ```bash
  # Di folder root UAS_NLP
  uvicorn backend.main:app --reload --port 8000
  ```
  API akan tersedia di: `http://localhost:8000` dan Swagger Docs di `http://localhost:8000/docs`.

* **Jalankan Frontend (Next.js)**:
  ```bash
  cd frontend
  npm run dev
  ```
  Aplikasi web dapat diakses di browser pada: `http://localhost:3000`.

---

## Cara Training Model

Anda dapat melatih ulang model ABSA (*Aspect-Based Sentiment Analysis*) dan NER (*Named Entity Recognition*) menggunakan dataset terbaru melalui dua cara:

### 1. Menggunakan Standalone Script (Sangat Direkomendasikan)
* **Training Model ABSA**:
  ```bash
  python src/train_absa.py
  ```
  *Output*: Menyimpan model terlatih ke `models/absa_model.joblib` dan laporan evaluasi ke `data/processed/absa_evaluation.json`.

* **Training Model NER**:
  ```bash
  python src/train_ner.py
  ```
  *Output*: Menyimpan model berbasis pola ke `models/ner_model.joblib` dan metrik token-level ke `data/ner/ner_evaluation.json`.

### 2. Menggunakan Notebook Eksperimen
Jalankan langkah-langkah eksperimen terurut dari rubrik UAS:
```bash
python notebooks/soal01_analisis_rancangan.py
python notebooks/soal02_preprocessing_similarity.py
python notebooks/soal03_absa_modeling.py
python notebooks/soal04_ner_bio_tagging.py
python notebooks/soal05_integrasi_uiux.py
```

### 3. Rekonstruksi Pipeline Data Lengkap (Membangun Ulang dari Raw Data)
Jika Anda memperbarui dataset mentah di `data/raw/corpus_master.csv` (ulasan baru) atau `data/raw/info_tempat.csv` (metadata baru), jalankan seluruh urutan skrip pipeline berikut untuk membangun ulang model, profil, dan indeks pencarian semantik dari awal:

1. **Preprocessing (Pembersihan Teks)**:
   ```bash
   python src/preprocessing.py
   ```
   *Proses*: Membersihkan ulasan mentah di `corpus_master.csv` dan menghasilkan `data/processed/reviews_clean.csv`.

2. **LLM Tagging (Anotasi Aspek & Sentimen)**:
   ```bash
   python src/cps_prompt1.py
   python src/cps_prompt2.py
   ```
   *Proses*: Melakukan ekstraksi aspek dan sentimen tagging ulasan bersih untuk memproduksi berkas `data/processed/reviews_tagged.csv`. (Menggunakan rule-based fallback jika Ollama lokal tidak aktif).

3. **Build Profile Sentimen (Agregasi Profil Tempat)**:
   ```bash
   python src/profile_builder.py
   ```
   *Proses*: Menggabungkan ulasan berlabel dengan metadata `info_tempat.csv` untuk merangkum performa per aspek lokasi kemah di `data/processed/place_profiles.json`.

4. **Build FAISS Embedding Index (Pencarian Semantik)**:
   ```bash
   python src/embedder.py
   ```
   *Proses*: Membuat representasi vektor (SBERT embeddings) dari profil tempat kemah dan membangun indeks FAISS (`data/embeddings/index.faiss`) untuk pencarian semantik.

5. **Latih Ulang Model ML Akhir**:
   Jalankan skrip latihan mandiri (`train_absa.py` & `train_ner.py`) seperti dijelaskan pada Poin 1 untuk memperbarui metrik evaluasi akhir.


---

## Contoh Penggunaan

### 1. Pengujian Model via CLI (Inference)
Gunakan skrip CLI interaktif untuk memprediksi sentimen ulasan dan mengekstrak entitas penting secara instan:
```bash
python src/predict.py --text "Camping di Gunung Prau harganya 25 ribu sangat asri pemandangannya" --mode both
```

**Hasil Output CLI**:
```text
============================================================
INPUT TEKS : "Camping di Gunung Prau harganya 25 ribu sangat asri pemandangannya"
============================================================

--- [ABSA Prediction] ---
  • Aspek: suasana      | Sentimen: POSITIF  | Kata Kunci: asri
  • Aspek: pemandangan  | Sentimen: POSITIF  | Kata Kunci: pemandangan, gunung
  • Aspek: harga        | Sentimen: POSITIF  | Kata Kunci: harga

--- [NER Entity Extraction] ---
  • [LOC] "Gunung Pra" (index: 11-21)
  • [PRICE] "25 ribu" (index: 32-39)
============================================================
```

### 2. API Request Rekomendasi Tempat (Semantic Search)
**Request Payload** (`POST /api/recommend`):
```json
{
  "query": "tempat camping keluarga sejuk toilet bersih",
  "k": 3
}
```

**Response Output**:
```json
{
  "query": "tempat camping keluarga sejuk toilet bersih",
  "results": [
    {
      "nama_tempat": "Pinusia Park",
      "skor_relevansi": 0.825,
      "kabupaten_kota": "Semarang",
      "htm": 20000,
      "fasilitas": "Toilet, Mushola, Camping Area, Cafe"
    }
  ]
}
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


