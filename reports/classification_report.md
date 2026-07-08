# Laporan Klasifikasi Model (Classification Report) — Kemah Finder

Dokumen ini menyajikan laporan kinerja kuantitatif dari model Machine Learning yang dikembangkan dalam proyek **Kemah Finder** untuk tugas UAS Pemrosesan Bahasa Alami Berbasis Teks.

---

## 1. Aspect-Based Sentiment Analysis (ABSA)

Model ABSA memprediksi polaritas sentimen (*positif*, *negatif*, atau *netral*) untuk aspek-aspek spesifik yang diulas oleh pengunjung tempat perkemahan.

### 1.1 Ringkasan Evaluasi (Test Set)
* **Algoritma**: TF-IDF Bigram Vectorizer + Logistic Regression (Stratified Balanced Class Weight)
* **Data Uji**: 882 catatan aspek-ulasan (20% dari total dataset)
* **Akurasi Keseluruhan (Accuracy)**: **97.39%**
* **Macro Average F1-Score**: **89.00%**
* **Weighted Average F1-Score**: **97.40%**

### 1.2 Tabel Classification Report ABSA
| Kelas Sentimen | Precision | Recall | F1-Score | Support (Jumlah Data) |
|---|---|---|---|---|
| **Negatif** | 0.87 | 0.87 | **0.87** | 76 |
| **Netral** | 0.79 | 0.85 | **0.81** | 13 |
| **Positif** | 0.99 | 0.99 | **0.99** | 793 |
| **Accuracy** | | | **0.97** | 882 |
| **Macro Average** | 0.88 | 0.90 | **0.89** | 882 |
| **Weighted Average** | 0.97 | 0.97 | **0.97** | 882 |

*Analisis Kinerja ABSA*: Model memiliki tingkat keandalan yang sangat tinggi (F1-score 99%) dalam mendeteksi sentimen positif karena mayoritas data latih bernilai positif. Untuk kelas minoritas seperti netral dan negatif, model masih mencatat performa yang sangat baik dengan F1-score di atas 80%, terbantu oleh strategi penyeimbangan kelas `class_weight='balanced'` pada Logistic Regression.

---

## 2. Named Entity Recognition (NER)

Model NER mengekstrak entitas penting dari ulasan teks berupa nama lokasi, pengelola, produk/sewaan, harga, waktu, dan kata kunci aspek.

### 2.1 Ringkasan Evaluasi (Token-Level)
* **Algoritma**: Rule-Based Regex & Finite State Automata (FSA)
* **Data Uji**: 77 kalimat beranotasi manual (566 token)
* **Token Accuracy**: **79.86%**
* **Macro Average F1-Score**: **65.27%**

### 2.2 Tabel Classification Report NER (Per Label BIO)
| Label Entitas | Precision | Recall | F1-Score | Support | Deskripsi Entitas |
|---|---|---|---|---|---|
| **B-ASPECT** | 0.23 | 0.77 | **0.35** | 13 | Awal entitas aspek (pemandangan, toilet, dll) |
| **B-LOC** | 0.78 | 0.89 | **0.83** | 36 | Awal nama lokasi/gunung |
| **B-ORG** | 1.00 | 0.89 | **0.94** | 9 | Awal nama organisasi/pengelola |
| **B-PRICE** | 1.00 | 0.95 | **0.97** | 20 | Awal penyebutan harga/HTM |
| **B-PROD** | 0.76 | 0.87 | **0.81** | 15 | Awal perlengkapan/sewa |
| **B-TIME** | 0.47 | 0.73 | **0.57** | 11 | Awal penunjuk waktu/durasi |
| **I-ASPECT** | 0.00 | 0.00 | **0.00** | 3 | Lanjutan entitas aspek |
| **I-LOC** | 0.50 | 0.39 | **0.44** | 31 | Lanjutan nama lokasi |
| **I-ORG** | 0.47 | 0.78 | **0.58** | 9 | Lanjutan nama organisasi |
| **I-PRICE** | 1.00 | 0.88 | **0.93** | 24 | Lanjutan penyebutan harga |
| **I-PROD** | 0.73 | 1.00 | **0.84** | 8 | Lanjutan perlengkapan/sewa |
| **I-TIME** | 0.71 | 0.45 | **0.56** | 11 | Lanjutan penunjuk waktu |

*Analisis Kinerja NER*: Model berbasis aturan (rule-based) ini sangat presisi dalam menangkap harga (`B-PRICE` F1-score 97%) dan organisasi (`B-ORG` F1-score 94%) karena pola numerik dan nama organisasi (Perhutani, TNGM) sangat konsisten. Namun, untuk entitas yang bersifat lebih variatif dan kontekstual seperti `ASPECT` dan `TIME`, model memerlukan optimasi pola regex tambahan atau transisi HMM yang lebih kompleks untuk menekan nilai positif palsu (false positives).
