# Data Dictionary — Project UAS NLP: Kemah Finder

Dokumen ini menjelaskan struktur data, nama kolom, jenis data, dan makna dari setiap dataset yang digunakan dalam project **Kemah Finder**.

---

## 1. Dataset Mentah (Raw Data)

### 1.1 `data/raw/corpus_master.csv`
Berisi kumpulan ulasan mentah hasil scraping dari Google Maps untuk berbagai tempat perkemahan.
* **Ukuran**: 1,767 baris (setelah dibatasi ke 10 tempat kemah master).
* **Kolom**:
  | Nama Kolom | Tipe Data | Deskripsi | Contoh Nilai |
  |---|---|---|---|
  | `Nama_Tempat` | String | Nama lokasi perkemahan sesuai nama di Google Maps. | "Pinusia Park" |
  | `Ulasan` | String | Teks ulasan mentah yang ditulis oleh pengunjung. | "Tempatnya sejuk banget, jalannya menanjak." |
  | `Rating` | Integer | Skor bintang yang diberikan pengunjung (skala 1 - 5). | 5 |

### 1.2 `data/raw/info_tempat.csv`
Berisi metadata informasi umum mengenai masing-masing tempat perkemahan.
* **Kolom**:
  | Nama Kolom | Tipe Data | Deskripsi | Contoh Nilai |
  |---|---|---|---|
  | `Nama_Tempat` | String | Nama lokasi perkemahan (sebagai key penghubung). | "Pinusia Park" |
  | `Kabupaten_Kota`| String | Kabupaten atau kota letak geografis perkemahan. | "Semarang" |
  | `HTM` | Integer | Estimasi Harga Tiket Masuk (dalam Rupiah). | 20000 |
  | `Fasilitas` | String | Daftar fasilitas utama yang dipisahkan oleh tanda koma. | "Toilet, Mushola, Listrik" |

---

## 2. Dataset Hasil Pemrosesan (Processed Data)

### 2.1 `data/processed/reviews_clean.csv`
Merupakan hasil pembersihan (*preprocessing*) teks ulasan dari `corpus_master.csv` menggunakan modul `preprocessing.py`.
* **Kolom**:
  | Nama Kolom | Tipe Data | Deskripsi | Contoh Nilai |
  |---|---|---|---|
  | `Nama_Tempat` | String | Nama lokasi perkemahan. | "Pinusia Park" |
  | `Teks_Mentah` | String | Teks ulasan sebelum dibersihkan. | "Tempatnya sejuk bgt..." |
  | `Teks_Bersih` | String | Teks setelah cleaning (lowercase, slangword fix, emoji removed). | "tempatnya sejuk sekali" |
  | `Rating` | Integer | Skor bintang dari pengunjung. | 5 |

### 2.2 `data/processed/reviews_tagged.csv` (atau `data/absa_dataset.csv`)
Dataset yang digunakan untuk melatih model ABSA (Aspect-Based Sentiment Analysis). Setiap ulasan dianalisis untuk aspek relevan dan polaritas sentimennya.
* **Kolom**:
  | Nama Kolom | Tipe Data | Deskripsi | Contoh Nilai |
  |---|---|---|---|
  | `Nama_Tempat` | String | Nama lokasi perkemahan. | "Pinusia Park" |
  | `Teks_Bersih` | String | Teks ulasan bersih. | "tempatnya sejuk sekali toilet kotor" |
  | `Aspek_Relevan`| JSON String | Array dari aspek-aspek yang terdeteksi di dalam ulasan. | `["suasana", "fasilitas"]` |
  | `Sentimen` | String | Sentimen keseluruhan ulasan (`positif`, `negatif`, `netral`). | "positif" |

---

## 3. Dataset Named Entity Recognition (NER)

### 3.1 `data/ner/ner_dataset.tsv` (atau `data/ner_bio_dataset.tsv`)
Dataset dengan format kolom berlabel BIO (*Beginning*, *Inside*, *Outside*) untuk melatih dan mengevaluasi model NER.
* **Format**: TSV (Tab Separated Values) dengan baris kosong sebagai pemisah kalimat.
* **Kolom**:
  | Nama Kolom | Tipe Data | Deskripsi | Contoh Nilai |
  |---|---|---|---|
  | `Token` | String | Kata/token hasil pemecahan kalimat. | "Gunung", "Prau", "25", "ribu" |
  | `Label` | String | Tag BIO sesuai skema entitas yang disepakati. | "B-LOC", "I-LOC", "B-PRICE", "I-PRICE" |

* **Daftar Entitas yang Didukung**:
  1. `LOC` (Location): Nama tempat geografis, gunung, atau bukit (misal: *Gunung Prau*, *Merbabu*).
  2. `ORG` (Organization): Pihak pengelola atau instansi (misal: *Perhutani*, *TNGM*).
  3. `PROD` (Product): Perlengkapan kemah atau fasilitas sewa (misal: *tenda dome*, *sleeping bag*).
  4. `PRICE` (Price): Nilai moneter atau tarif masuk/sewa (misal: *25 ribu*, *Rp 10.000*).
  5. `TIME` (Time): Waktu atau rentang perjalanan/kemah (misal: *subuh*, *3 jam*, *semalam*).
  6. `ASPECT` (Aspect): Kata kunci yang merepresentasikan fitur kemah (misal: *pemandangan*, *toilet*, *kebersihan*).
