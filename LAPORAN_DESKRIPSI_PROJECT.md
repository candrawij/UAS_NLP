# LAPORAN DESKRIPSI PROJECT — UAS NLP: Kemah Finder

**Mata Kuliah:** Pemrosesan Bahasa Alami Berbasis Teks  
**Universitas:** UDINUS  
**Folder Project:** `E:\UAS_NLP`  

---

## 1. Gambaran Umum Project

**Kemah Finder** adalah aplikasi sistem rekomendasi tempat perkemahan di Jawa Tengah & DIY berbasis NLP. Sistem ini memproses 1,767 ulasan Google Maps dari 10 lokasi perkemahan pilihan (sesuai dataset master terbaru), mengaplikasikan teknik NLP modern mulai dari preprocessing, ABSA, NER, hingga semantic search dengan antarmuka web interaktif.

| Aspek | Detail |
|---|---|
| Domain | Wisata alam / perkemahan (Jawa Tengah & DIY) |
| Dataset | 1,767 ulasan Google Maps teranotasi, 10 tempat kemah utama |
| Backend | FastAPI (Python) + Uvicorn |
| Frontend | Next.js 14 (React + TypeScript + Tailwind CSS) |
| ML Core | SBERT (384-d), FAISS, TF-IDF, Logistic Regression, Rule-Based NER |
| Bahasa Teks | Indonesia (informal, slang, typo, singkatan) |

---

## 2. Struktur Folder Lengkap

```
E:\UAS_NLP\
├── data/
│   ├── raw/                    ← corpus_master.csv (10 tempat) & info_tempat.csv
│   ├── processed/              ← reviews_clean.csv, reviews_tagged.csv, absa_evaluation.json
│   ├── embeddings/             ← FAISS index + numpy embeddings SBERT
│   ├── ner/                    ← ner_dataset.tsv (BIO format) & ner_evaluation.json
│   ├── absa_dataset.csv        ← Salinan dataset ABSA untuk pengumpulan UAS
│   ├── ner_bio_dataset.tsv     ← Salinan dataset NER BIO untuk pengumpulan UAS
│   └── data_dictionary.md      ← Kamus data lengkap untuk seluruh dataset
├── notebooks/                  ← 5 notebook Python per soal UAS (soal01–soal05)
├── src/                        ← Modul ML: preprocessing, embedder, retriever, ner, train, predict, utils
├── backend/                    ← FastAPI backend (11 endpoint)
├── frontend/                   ← Next.js 14 frontend (11 halaman)
├── models/                     ← absa_model.joblib + ner_model.joblib
├── evaluation/                 ← Ground truth & retrieval evaluation
├── proof/                      ← Log running program & screenshots
├── .env                        ← Konfigurasi environment
├── requirements.txt            ← Dependensi Python
└── README.md                   ← Panduan setup dan menjalankan project
```

---

## 3. Komponen Utama

### 3.1 Dataset

| File | Deskripsi | Ukuran |
|---|---|---|
| `data/raw/corpus_master.csv` | Ulasan Google Maps mentah (10 tempat) | 1,767 baris |
| `data/raw/info_tempat.csv` | Metadata tempat kemah (harga, fasilitas, dll) | 57 baris |
| `data/processed/reviews_clean.csv` | Ulasan setelah preprocessing | 1,767 baris |
| `data/processed/reviews_tagged.csv` | Anotasi ABSA (aspek + sentimen) | 1,767 baris (4,406 aspek) |
| `data/processed/place_profiles.json` | Profil sentimen agregat 10 tempat kemah | 10 profil |
| `data/ner/ner_dataset.tsv` | Dataset BIO manual (6 entitas) | 77 kalimat, 566 token |

### 3.2 Modul ML (src/)

| Modul | Fungsi |
|---|---|
| `preprocessing.py` | 6-tahap pipeline: perbaikan encoding, pembersihan URL/emoji, normalisasi slang/typo, tokenisasi, filter. |
| `embedder.py` | Encoding teks profil menggunakan SBERT (384 dimensi) → FAISS IndexFlatIP. |
| `retriever.py` | Pencarian semantik + pemfilteran aspek + perankingan berbobot (α=0.7, β=0.2, γ=0.1). |
| `ner_entity_extractor.py` | Ekstrasi entitas (LOC, ORG, PROD, PRICE, TIME, ASPECT) dengan Regex & FSA. |
| `train_absa.py` | Melatih dan mengevaluasi model ABSA secara mandiri. |
| `train_ner.py` | Melatih dan mengevaluasi model NER secara mandiri. |
| `predict.py` | CLI interaktif untuk pengujian prediksi ABSA dan NER secara real-time. |
| `utils.py` | Utilitas umum pembaca/penyimpan file JSON dan pembersihan string sederhana. |

### 3.3 Backend API (backend/)

FastAPI menyediakan 11 endpoint:
* `GET /api/health` — Status ketersediaan server
* `POST /api/recommend` — Pencarian semantik tempat kemah
* `GET /api/places` — Daftar seluruh tempat kemah
* `GET /api/places/{name}` — Detail profil satu tempat kemah
* `POST /api/absa/predict` — Prediksi sentimen ABSA teks tunggal
* `POST /api/absa/batch-predict` — Prediksi sentimen ABSA massal (upload ulasan)
* `GET /api/absa/analyze/{place}` — Agregasi ulasan per aspek suatu tempat
* `POST /api/ner/predict` — Ekstraksi entitas NER pada ulasan masukan
* `GET /api/dashboard/metrics` — Mengambil data evaluasi performa model ABSA & NER
* `GET/POST /api/admin/places` — Manajemen data tempat kemah oleh admin
* `PUT/DELETE /api/admin/places/{id}` — Pembaruan dan penghapusan data tempat kemah

### 3.4 Frontend (frontend/)

Aplikasi web interaktif dengan Next.js 14, memiliki 11 halaman:
* `/` — Kotak pencarian semantik (search bar) + saran query + riwayat pencarian.
* `/results` — Daftar rekomendasi kemah terbaik dengan skor relevansi & bar aspek.
* `/place/[id]` — Detail lengkap tempat kemah (rating aspek, ulasan positif/negatif).
* `/catalog` — Katalog daftar semua tempat berkemah di Jawa Tengah & DIY.
* `/absa` — Pengujian model ABSA secara langsung (real-time sentiment prediction).
* `/ner` — Visualisasi interaktif hasil ekstraksi entitas (LOC, ORG, PROD, PRICE, TIME, ASPECT).
* `/upload` — Fitur pengunggahan file CSV ulasan untuk dianalisis secara massal.
* `/dashboard` — Visualisasi real-time performa ML (Akurasi, F1-Score, Tabel Metrik).
* `/guide` — Halaman panduan langkah-demi-langkah bagi pengguna non-teknis.
* `/admin` — Dasbor manajemen admin untuk mengelola tempat perkemahan.
* `/about` — Halaman informasi dan deskripsi proyek kelompok.

---

## 4. Metrik Evaluasi Model

### ABSA (Soal 03)
* **Algoritma**: TF-IDF Bigram + Logistic Regression (Stratified & Balanced)
* **Accuracy**: **97.39%**
* **Macro F1-Score**: **89.00%**

Laporan klasifikasi per kelas sentimen:
| Kelas | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|
| Negatif | 0.87 | 0.87 | 0.87 | 76 |
| Netral | 0.79 | 0.85 | 0.81 | 13 |
| Positif | 0.99 | 0.99 | 0.99 | 793 |

### NER (Soal 04)
* **Algoritma**: Rule-Based Regex / FSA
* **Token Accuracy**: **79.86%**
* **Macro F1-Score**: **65.27%**

Kinerja per tipe entitas (BIO Tagging):
| Entitas | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|
| `B-ASPECT` | 0.23 | 0.77 | **0.35** | 13 |
| `B-LOC` | 0.78 | 0.89 | **0.83** | 36 |
| `B-ORG` | 1.00 | 0.89 | **0.94** | 9 |
| `B-PRICE` | 1.00 | 0.95 | **0.97** | 20 |
| `B-PROD` | 0.76 | 0.87 | **0.81** | 15 |
| `B-TIME` | 0.47 | 0.73 | **0.57** | 11 |
| `I-LOC` | 0.50 | 0.39 | **0.44** | 31 |
| `I-ORG` | 0.47 | 0.78 | **0.58** | 9 |
| `I-PRICE` | 1.00 | 0.88 | **0.93** | 24 |
| `I-PROD` | 0.73 | 1.00 | **0.84** | 8 |
| `I-TIME` | 0.71 | 0.45 | **0.56** | 11 |

---

## 5. Alur Data End-to-End

```
[Scraped Google Maps] ──> corpus_master.csv (1,767 ulasan dari 10 tempat)
                                │
                                ├──> [preprocessing.py]
                                │          │
                                │          ▼
                                │    reviews_clean.csv (1,767 ulasan bersih)
                                │          │
                                │          ▼ [Aspect & Sentiment Anotasi]
                                │    reviews_tagged.csv / absa_dataset.csv
                                │          │
                                │          ▼
                                ├──────────┴──────────┐
                                ▼                     ▼
                       [train_absa.py]         [profile_builder.py]
                                │                     │
                                ▼                     ▼
                        absa_model.joblib      place_profiles.json (10 profil)
                        absa_evaluation.json          │
                                                      ▼ [embedder.py via SBERT]
                                               FAISS Index & Embeddings (index.faiss)
                                                      │
                                                      ▼
                                            [FastAPI Backend Server] <── ner_model.joblib
                                                      │
                                                      ▼ [JSON API]
                                            [Next.js 14 Frontend UI]
```
