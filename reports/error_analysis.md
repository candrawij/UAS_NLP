# Laporan Analisis Kesalahan (Error Analysis Report) — Kemah Finder

Dokumen ini mendiagnosis kesalahan-kesalahan prediksi (*prediction errors*) yang dihasilkan oleh model **ABSA** dan **NER** selama tahap evaluasi kuantitatif.

---

## 1. Analisis Kesalahan ABSA (Sentiment Classifier)

Pada data uji (test set) yang berjumlah 882 catatan, terdapat **23 sampel kesalahan** prediksi. Berikut adalah sampel kesalahan aktual beserta analisis penyebabnya.

### 1.1 Sampel Kesalahan Aktual
1. **Kasus #1 (Ulasan mengenai harga)**:
   * **Teks**: *"Tempatnya bagus sangat cantik penataan tamannya. Semua spot bisa jadi latar foto! Cocok banget buat piknik, Sayaangg bgt ga boleh bawa makanan dari luar, walaupun di dalam ada yg jualan dan dapet potongan harga dari tiket masuk tapi harganya mahal menurut aku..."*
   * **Aspek**: `harga`
   * **Label Sebenarnya (True)**: `POSITIF`
   * **Label Prediksi (Pred)**: `NEGATIF`
   * **Analisis**: Pengunjung memberikan keluhan mengenai harga tiket yang mahal dan barang bawaan disita. Namun, pelabelan ulasan ini di dataset sebenarnya dilabeli `POSITIF` (kemungkinan karena ada potongan harga tiket), sehingga model yang memprediksi `NEGATIF` secara semantik justru lebih tepat namun dianggap salah karena ketidakcocokan anotasi data mentah (*noisy ground truth*).

2. **Kasus #2 (Ulasan mengenai pemandangan)**:
   * **Teks**: *"...Faktanya byk yg bawa stroller bayi & kursi roda lansia akhirnya harus angkat2 mulu karena dg tempat seluas itu malah kebanyakan tangga, batu2 kerikil & turunan tajam tanpa pegangan... Sayang sekali, fasilitas lengkap but rule of service & food quality very2 bad. Sengaja gak pake foto, biar fokus dg sistemnya bukan orang2nya. Terutama bagian pengecekan depan yg absurd."*
   * **Aspek**: `pemandangan`
   * **Label Sebenarnya (True)**: `POSITIF`
   * **Label Prediksi (Pred)**: `NEGATIF`
   * **Analisis**: Ulasan ini murni berisi keluhan fasilitas tangga, jalan kerikil, larangan membawa makanan, dan kualitas makanan yang buruk. Tidak ada pujian terhadap pemandangan. Pelabelan asli `POSITIF` untuk aspek pemandangan di dataset ulasan ini kemungkinan disebabkan oleh kesalahan pelabelan LLM (*anotation noise*) saat mengasumsikan tempat wisata alam selalu memiliki pemandangan positif.

3. **Kasus #3 (Ulasan mengenai harga)**:
   * **Teks**: *"...saya antri bayar makanan dan mau beli minuman SEBELUMNYA SAYA SUDAH DISROBOT ANTRIAN... Paling kesel pas gaboleh bawa makanan masuk... Sayang sekali, fasilitas lengkap..."*
   * **Aspek**: `harga`
   * **Label Sebenarnya (True)**: `POSITIF`
   * **Label Prediksi (Pred)**: `NEGATIF`
   * **Analisis**: Ulasan membahas antrean kasir diserobot dan keluhan pelayanan cafe. Model memprediksi sentimen `NEGATIF` karena teks dipenuhi luapan amarah ("MARAH KECEWA PENN MAKI MAKI"). Anotasi data asli melabelinya `POSITIF` untuk aspek harga (mungkin karena ada kalimat "Cuman menang murah doang"), yang memicu *false mismatch*.

4. **Kasus #4 (Ulasan mengenai harga)**:
   * **Teks**: *"Rame setelah sekian lama tidak ke sini, dulu sepi cuma bayar parkir saja. Tapi sekarang juga lebih terlihat dikelola"*
   * **Aspek**: `harga`
   * **Label Sebenarnya (True)**: `POSITIF`
   * **Label Prediksi (Pred)**: `NEGATIF`
   * **Analisis**: Teks menyebutkan kata "cuma bayar parkir saja" (dulu murah/gratis) dibandingkan sekarang yang harus membayar tiket masuk. Model memprediksi `NEGATIF` karena menganggap ada keluhan komersialisasi tempat, sementara pelabel asli menganggap "terlihat dikelola" sebagai sentimen positif keseluruhan.

5. **Kasus #5 (Ulasan mengenai suasana)**:
   * **Teks**: *"Sayangnya masih banyak yg merokok dan tidak ada peraturan ketat, pdhl pgn menikmati udara segar bebas asap rokok. Jauh" kesini dan serasa percuma"*
   * **Aspek**: `suasana`
   * **Label Sebenarnya (True)**: `NEGATIF`
   * **Label Prediksi (Pred)**: `POSITIF`
   * **Analisis**: Kalimat mengandung negasi bersyarat ("pgn menikmati udara segar bebas asap rokok... serasa percuma"). Pengaruh kata positif seperti "menikmati", "segar", "bebas" membingungkan pembobotan TF-IDF Logistic Regression sehingga memprediksi kelas mayoritas (`POSITIF`) alih-alih menangkap kekecewaan akhir di frasa "serasa percuma".

### 1.2 Akar Masalah Utama ABSA
1. **Noise Anotasi Awal (LLM Labeling Noise)**: LLM pengannotasi otomatis kadang-kadang salah memberikan label sentimen pada ulasan panjang yang membingungkan, sehingga data validasi memiliki label target yang tidak konsisten secara logika.
2. **Keterbatasan Bag-of-Words (TF-IDF)**: TF-IDF mengabaikan urutan kata. Kata negasi seperti "tidak nyaman" seringkali hanya dihitung sebagai kontribusi kata "nyaman" jika n-gram tidak menangkapnya secara presisi, atau tertutup oleh kata positif lain di dalam kalimat yang sama.

---

## 2. Analisis Kesalahan NER (Named Entity Extraction)

Selama pengujian token-level pada dataset BIO, terdapat kesalahan identifikasi label token. Berikut adalah diagnosis kesalahannya.

### 2.1 Jenis Kesalahan NER & Contoh Kasus

1. **Masalah Tokenisasi Kasar (Punctuation Attachment)**:
   * **Kasus**: Kata "25.000," (dengan tanda koma di belakang) atau "Selo." (dengan titik).
   * **Error**: Label Sebenarnya: `B-PRICE` atau `B-LOC`, Label Prediksi: `O`.
   * **Penyebab**: Fungsi pembagi token hanya menggunakan spasi biasa `split(' ')`. Tanda baca yang melekat pada angka atau kata mengubah bentuk string sehingga regex pencarian angka bersih (`^\d+$` atau nama kota) tidak tercocokkan.

2. **Ambiguitas Kata Umum (LOC False Positive)**:
   * **Kasus**: Kata "Selo" atau "Prau" dalam kalimat *"Saya naik via Selo"* ditag sebagai `B-LOC`.
   * **Error**: Pada beberapa anotasi manual, token penunjuk jalur pendakian seperti "via" dan "jalur" ditandai sebagai `O` sedangkan nama desanya diberi tag lokasi. Regex berhasil menangkap "Selo" sebagai `B-LOC` namun gagal menangkap konsistensi struktur multi-token (seperti `I-LOC`).

3. **Pola Harga Multi-token (PRICE False Negative)**:
   * **Kasus**: Frasa *"50 ribu rupiah"*
   * **Error**: Token "50" diprediksi `B-PRICE`, token "ribu" diprediksi `I-PRICE`, namun token "rupiah" diprediksi `O`.
   * **Penyebab**: Pola regex untuk mendeteksi `I-PRICE` hanya berfokus pada kata "ribu" atau "juta", sehingga satuan mata uang "rupiah" terlewat dan dilabeli sebagai `O` (Outside).

4. **Ketiadaan Konteks Kalimat (ASPECT Overlap)**:
   * **Kasus**: Kata *"pemandangan"* dalam kalimat *"pemandangan di sana biasa saja"*.
   * **Error**: Model regex mencocokkan kata kunci pemandangan secara langsung sebagai `B-ASPECT` tanpa memedulikan apakah kata tersebut berfungsi sebagai subjek kalimat utama atau pelengkap biasa.

### 2.2 Akar Masalah Utama NER & Solusi Perbaikan
1. **Akar Masalah**: Sistem menggunakan metode berbasis aturan (*Rule-Based Regex*) yang kaku. Aturan regex tidak memiliki ingatan konteks (*state memory*) terhadap token sebelum atau sesudahnya secara probabilistik.
2. **Solusi Perbaikan**:
   * Menggunakan pustaka tokenisasi standar seperti `nltk.word_tokenize` atau tokenisasi bawaan `SpaCy` agar tanda baca terpisah dari kata sebelum evaluasi.
   * Meningkatkan metode klasifikasi token menggunakan algoritma berbasis urutan probabilistik seperti **Conditional Random Fields (CRF)** atau **Hidden Markov Model (HMM)** terlatih untuk mempelajari transisi tag BIO secara kontekstual.
