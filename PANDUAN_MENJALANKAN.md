# PANDUAN MENJALANKAN PROJECT — UAS NLP: Kemah Finder

**Mata Kuliah:** Pemrosesan Bahasa Alami Berbasis Teks | **UDINUS 2025/2026**

---

## PRASYARAT SISTEM

| Kebutuhan | Versi | Cek Perintah |
|---|---|---|
| Python | 3.10+ | `python --version` |
| Node.js | 18+ | `node --version` |
| npm | 9+ | `npm --version` |
| Git | any | `git --version` |
| Ollama (opsional) | latest | `ollama --version` |

---

## LANGKAH 1: SETUP AWAL

### 1.1 Clone / Buka Folder Project
```bash
cd E:\UAS_NLP
```

### 1.2 Install Dependensi Python
```bash
pip install -r requirements.txt
```

### 1.3 Konfigurasi Environment
```bash
# Salin template env
copy .env.example .env
```
Edit file `.env` dan pastikan `SAGCN_ROOT` mengarah ke folder project:
```env
SAGCN_ROOT=E:/UAS_NLP
BACKEND_PORT=8000
ALLOWED_ORIGINS=http://localhost:3000
EMBEDDING_MODEL=paraphrase-multilingual-MiniLM-L12-v2
```

### 1.4 Install Dependensi Frontend
```bash
cd E:\UAS_NLP\frontend
npm install
```

---

## LANGKAH 2: MENJALANKAN NOTEBOOK EKSPERIMEN (SOAL 01-05)

> Semua perintah dijalankan dari `E:\UAS_NLP\` dengan PowerShell atau CMD.

### Soal 01 — Analisis Masalah & Rancangan Sistem
```bash
python notebooks/soal01_analisis_rancangan.py
```
**Output:** Analisis domain, arsitektur sistem, distribusi data, pemetaan 10 materi NLP.

### Soal 02 — Preprocessing, Regex/FSA, Representasi, Similarity
```bash
python notebooks/soal02_preprocessing_similarity.py
```
**Output:** `notebooks/fig1_token_distribution.png`, `fig2_sparsity.png`, `fig3_med_heatmap.png`, `fig4_cosine_heatmap.png`, `fig5_top_tfidf.png`, `JAWABAN_SOAL02.md`

### Soal 03 — ABSA Modeling & Evaluasi Klasifikasi
```bash
python notebooks/soal03_absa_modeling.py
```
**Output:** `notebooks/fig6_confusion_matrix.png`, `notebooks/JAWABAN_SOAL03.md`, `models/absa_model.joblib`

### Soal 04 — NER, BIO Tagging, POS/HMM
```bash
# (Opsional) Regenerate dataset BIO jika belum ada
python data/ner/generate_ner_dataset.py

# Jalankan pipeline NER lengkap
python notebooks/soal04_ner_bio_tagging.py
```
**Output:** `notebooks/fig7_ner_distribution.png`, `fig8_ner_performance.png`, `models/ner_model.joblib`, `data/ner/ner_evaluation.json`

### Soal 05 — Integrasi UI/UX Final
```bash
python notebooks/soal05_integrasi_uiux.py
```
**Output:** Laporan integrasi penuh, verifikasi semua model dan data.

---

## LANGKAH 3: MENJALANKAN APLIKASI WEB

### 3.1 Jalankan Backend (FastAPI + Uvicorn)
```bash
# Di folder E:\UAS_NLP
uvicorn backend.main:app --reload --port 8000
```
- API tersedia di: **http://localhost:8000**
- Dokumentasi Swagger: **http://localhost:8000/docs**
- Health check: **http://localhost:8000/api/health**

> **Catatan:** Server memuat model SBERT saat startup — tunggu beberapa detik hingga muncul log `[RecommenderService] [OK] Siap`.

### 3.2 Jalankan Frontend (Next.js)
```bash
# Di folder E:\UAS_NLP\frontend (buka terminal baru)
cd E:\UAS_NLP\frontend
npm run dev
```
- Aplikasi tersedia di: **http://localhost:3000**

### 3.3 (Opsional) Jalankan Ollama untuk LLM Tagging
```bash
# Terminal terpisah
ollama serve
ollama pull qwen2.5:3b
```

---

## LANGKAH 4: PENGUJIAN API

### Cek Health
```bash
curl http://localhost:8000/api/health
```

### Uji Rekomendasi
```bash
curl -X POST http://localhost:8000/api/recommend `
  -H "Content-Type: application/json" `
  -d "{\"query\": \"tempat camping pemandangan indah akses mudah\", \"k\": 5}"
```

### Uji ABSA
```bash
curl -X POST http://localhost:8000/api/absa/predict `
  -H "Content-Type: application/json" `
  -d "{\"text\": \"Toiletnya bersih banget tapi akses jalannya rusak parah\"}"
```

---

## LANGKAH 5: MENJALANKAN PIPELINE DATA (JIKA INGIN REBUILD)

> Hanya perlu dijalankan jika ingin membangun ulang dari data mentah.

### 5.1 Preprocessing (Pembersihan Teks)
```bash
python src/preprocessing.py
```

### 5.2 LLM Tagging (Bisa jalan dengan rule-based fallback)
```bash
# Untuk aspect extraction
python src/cps_prompt1.py
# Untuk tagging sentimen & aspek
python src/cps_prompt2.py
```

### 5.3 Build Profile Sentimen (Agregasi)
```bash
python src/profile_builder.py
```

### 5.4 Build FAISS Embedding Index
```bash
python src/embedder.py
```

### 5.5 Retrain Model Machine Learning
```bash
# Melatih ulang model ABSA Naive Bayes (via Notebook atau Script Standalone)
python notebooks/soal03_absa_modeling.py
python src/train_absa.py

# Melatih ulang model NER Rule-Based (via Notebook atau Script Standalone)
python notebooks/soal04_ner_bio_tagging.py
python src/train_ner.py
```

### 5.6 Pengujian Model via CLI (Inference)
```bash
python src/predict.py --text "Tenda dome bocor di Gunung Prau harganya 25 ribu" --mode both
```

---

## STRUKTUR PERINTAH QUICK START

```
Terminal 1: uvicorn backend.main:app --reload --port 8000 (dari E:\UAS_NLP)
Terminal 2: npm run dev                                   (dari E:\UAS_NLP\frontend)
Browser   : http://localhost:3000
```

---

## TROUBLESHOOTING

| Error | Penyebab | Solusi |
|---|---|---|
| `OSError: SAGCN_ROOT tidak ditemukan` | File `.env` tidak ada | Buat dari `.env.example` dan set `SAGCN_ROOT=E:/UAS_NLP` |
| `FileNotFoundError: index.faiss` | Index FAISS belum dibuat | Jalankan `python run_pipeline.py --step embed` |
| `ModuleNotFoundError: faiss` | FAISS belum install | `pip install faiss-cpu` |
| `Port 8000 already in use` | Ada server lain di port 8000 | Gunakan `--port 8001` atau matikan proses |
| `UnicodeEncodeError` saat jalankan notebook | Encoding console | Set `$env:PYTHONIOENCODING = "utf-8"` sebelum jalankan |
| Frontend tidak bisa connect ke backend | CORS atau port salah | Cek `.env` `ALLOWED_ORIGINS=http://localhost:3000` |

---

## LOG RUNNING (Bukti Semua Program Berhasil)

Log running tersimpan di folder `proof/`:
- `proof/log_soal01.txt` — 206 baris, exit 0 ✓
- `proof/log_soal02.txt` — 394 baris, exit 0 ✓
- `proof/log_soal03.txt` — 85 baris, exit 0 ✓
- `proof/log_soal04.txt` — 335 baris, exit 0 ✓
- `proof/log_soal05.txt` — 197 baris, exit 0 ✓
- Backend health check: `{"status":"ok","index_loaded":true,"total_places":10,"is_model_loaded":true}` ✓
