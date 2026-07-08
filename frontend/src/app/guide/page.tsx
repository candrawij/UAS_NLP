import Link from "next/link";

export default function GuidePage() {
  return (
    <main className="max-w-4xl mx-auto px-4 py-12 pb-24 space-y-12">
      <div className="text-center">
        <h1 className="text-4xl font-heading font-black text-gray-900 mb-4 tracking-tight">📖 Panduan Pengguna</h1>
        <p className="text-lg text-gray-600 max-w-2xl mx-auto">
          Cara menggunakan fitur-fitur di aplikasi KemahKu
        </p>
      </div>

      <div className="space-y-8">
        
        {/* Fitur 1: Pencarian */}
        <section className="bg-white p-8 rounded-3xl shadow-sm border border-gray-100 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-2 h-full bg-forest-500"></div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4 flex items-center gap-3">
            <span className="text-3xl">🔍</span> Pencarian Semantik
          </h2>
          <p className="text-gray-600 mb-4 leading-relaxed">
            Sistem menggunakan model <strong>Sentence-BERT (SBERT)</strong> untuk memahami makna di balik kata yang Anda ketik. Anda tidak perlu mengetik nama tempat yang pasti, cukup ketik deskripsi atau suasana yang Anda cari.
          </p>
          <div className="bg-gray-50 p-4 rounded-xl border border-gray-200">
            <h4 className="font-semibold text-gray-800 mb-2">Contoh Pencarian:</h4>
            <ul className="list-disc list-inside text-gray-600 space-y-1">
              <li>"tempat kemah yang pemandangannya indah dan harga murah"</li>
              <li>"camping keluarga aman untuk anak kecil"</li>
              <li>"lokasi dekat danau atau telaga"</li>
            </ul>
          </div>
          <div className="mt-6 text-sm text-gray-500 italic">
            *Hasil akan diurutkan berdasarkan kesamaan makna (cosine similarity) dengan profil sentimen tempat kemah.
          </div>
        </section>

        {/* Fitur 2: ABSA */}
        <section className="bg-white p-8 rounded-3xl shadow-sm border border-gray-100 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-2 h-full bg-amber-500"></div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4 flex items-center gap-3">
            <span className="text-3xl">🎭</span> Uji Sentimen (ABSA)
          </h2>
          <p className="text-gray-600 mb-4 leading-relaxed">
            Gunakan halaman <Link href="/absa" className="text-forest-600 hover:underline">ABSA</Link> untuk menguji model Machine Learning kami dalam mendeteksi sentimen per aspek dari sebuah ulasan secara real-time.
          </p>
          <div className="grid md:grid-cols-2 gap-4">
            <div className="bg-green-50 p-4 rounded-xl border border-green-100">
              <h4 className="font-bold text-green-800 mb-2">Aspek Positif</h4>
              <p className="text-sm text-green-700">Contoh: "Pemandangannya sangat memukau dan udara segar"</p>
            </div>
            <div className="bg-red-50 p-4 rounded-xl border border-red-100">
              <h4 className="font-bold text-red-800 mb-2">Aspek Negatif</h4>
              <p className="text-sm text-red-700">Contoh: "Toiletnya kotor dan fasilitas kurang terawat"</p>
            </div>
          </div>
        </section>

        {/* Fitur 3: NER */}
        <section className="bg-white p-8 rounded-3xl shadow-sm border border-gray-100 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-2 h-full bg-blue-500"></div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4 flex items-center gap-3">
            <span className="text-3xl">🏷️</span> Named Entity Recognition (NER)
          </h2>
          <p className="text-gray-600 mb-4 leading-relaxed">
            Halaman <Link href="/ner" className="text-forest-600 hover:underline">NER</Link> berfungsi untuk mengekstrak entitas penting dari teks menggunakan pola Rule-Based (Regex).
          </p>
          <ul className="grid grid-cols-2 gap-2 text-sm text-gray-600">
            <li className="flex items-center gap-2"><span className="w-3 h-3 bg-blue-200 rounded-full"></span> <b>LOC</b>: Lokasi (Misal: Gunung Merbabu)</li>
            <li className="flex items-center gap-2"><span className="w-3 h-3 bg-green-200 rounded-full"></span> <b>PRICE</b>: Harga (Misal: Rp 20.000)</li>
            <li className="flex items-center gap-2"><span className="w-3 h-3 bg-pink-200 rounded-full"></span> <b>ASPECT</b>: Aspek Penilaian (Misal: toilet)</li>
            <li className="flex items-center gap-2"><span className="w-3 h-3 bg-amber-200 rounded-full"></span> <b>PROD</b>: Produk/Alat (Misal: tenda)</li>
            <li className="flex items-center gap-2"><span className="w-3 h-3 bg-orange-200 rounded-full"></span> <b>TIME</b>: Waktu (Misal: 3 jam)</li>
            <li className="flex items-center gap-2"><span className="w-3 h-3 bg-purple-200 rounded-full"></span> <b>ORG</b>: Organisasi (Misal: Perhutani)</li>
          </ul>
        </section>

        {/* Fitur 4: Upload CSV */}
        <section className="bg-white p-8 rounded-3xl shadow-sm border border-gray-100 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-2 h-full bg-purple-500"></div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4 flex items-center gap-3">
            <span className="text-3xl">📁</span> Upload CSV (Batch Processing)
          </h2>
          <p className="text-gray-600 mb-4 leading-relaxed">
            Di halaman <Link href="/upload" className="text-forest-600 hover:underline">Upload</Link>, Anda dapat memproses banyak ulasan sekaligus.
          </p>
          <div className="bg-gray-50 p-4 rounded-xl text-sm text-gray-700">
            <strong>Format File yang Didukung:</strong> <code>.csv</code> atau <code>.txt</code>. Pastikan setiap baris berisi satu ulasan.
          </div>
        </section>

      </div>
    </main>
  );
}
