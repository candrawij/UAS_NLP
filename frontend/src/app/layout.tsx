import type { Metadata } from "next";
import "./globals.css";
import Navbar from "@/components/Navbar";

export const metadata: Metadata = {
  title: {
    default: "KemahKu — Cari Tempat Kemah Terbaik",
    template: "%s | KemahKu",
  },
  description:
    "Rekomendasi tempat kemah terbaik di Jawa Tengah & DIY berbasis AI. Temukan lokasi yang sesuai preferensi Anda hanya dengan mendeskripsikan keinginan Anda.",
  keywords: ["tempat kemah", "camping ground", "wisata alam", "Jogja", "Jawa Tengah", "rekomendasi kemah"],
  openGraph: {
    title: "KemahKu — Cari Tempat Kemah Terbaik",
    description: "Rekomendasi tempat kemah berbasis AI untuk Jawa Tengah & DIY",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="id">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap"
          rel="stylesheet"
        />
        <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🏕️</text></svg>" />
      </head>
      <body className="bg-gray-50 text-gray-900 font-body antialiased">
        <Navbar />
        {children}
      </body>
    </html>
  );
}
