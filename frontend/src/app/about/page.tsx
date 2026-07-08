import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Tentang KemahKu",
  description: "Tentang sistem rekomendasi tempat kemah berbasis AI KemahKu",
};

export default function AboutPage() {
  return (
    <main className="min-h-screen bg-gray-50">
      <div className="max-w-3xl mx-auto px-4 py-12">
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-8">
          <h1 className="font-heading font-bold text-2xl text-gray-900 mb-4">
            Tentang KemahKu
          </h1>

          <div className="space-y-6 text-sm text-gray-600 leading-relaxed">
            <p>
              <strong className="text-gray-800">KemahKu</strong> adalah mesin pencari rekomendasi
              tempat kemah berbasis semantik untuk wilayah Jawa Tengah dan DIY.
              Website ini dibangun sebagai demonstrasi sistem rekomendasi AI yang menggunakan
              metode CPS dari SAGCN (Liu et al., 2025).
            </p>

            <div>
              <h2 className="font-heading font-semibold text-gray-800 text-base mb-2">
                Teknologi yang Digunakan
              </h2>
              <ul className="list-disc list-inside space-y-1">
                <li>Semantic search dengan Sentence-BERT (multilingual)</li>
                <li>FAISS untuk pencarian vektor cepat</li>
                <li>FastAPI (Python) sebagai backend API</li>
                <li>Next.js 16 (React) untuk frontend</li>
                <li>Data ulasan dari Google Maps yang diproses pipeline SAGCN</li>
              </ul>
            </div>

            <div>
              <h2 className="font-heading font-semibold text-gray-800 text-base mb-2">
                Referensi
              </h2>
              <p className="text-xs text-gray-500">
                Liu, F., Liu, Y., Chen, H., Cheng, Z., Nie, L., &amp; Kankanhalli, M. (2025).
                Understanding before recommendation: Semantic aspect-aware review exploitation via
                large language models. <em>ACM Transactions on Information Systems</em>, 43(2), 1–26.
              </p>
            </div>

            <div className="pt-4 border-t border-gray-100">
              <Link
                href="/"
                className="inline-flex items-center gap-2 text-forest-700 font-medium hover:text-forest-900 transition-colors text-sm"
              >
                ← Kembali ke Beranda
              </Link>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
