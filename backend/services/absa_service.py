"""
backend/services/absa_service.py
Service untuk memuat dan menjalankan prediksi Aspect-Based Sentiment Analysis (ABSA).
"""
import joblib
import pandas as pd
import re

from backend.config import ABSA_MODEL_PATH

# Kata kunci aspek untuk mendeteksi aspek dari ulasan pengguna
ASPEK_KEYWORDS = {
    "suasana":     ["tenang", "nyaman", "asri", "sejuk", "dingin", "segar", "syahdu", "damai",
                    "sunyi", "sepi", "ramai", "healing", "slow", "santai", "atmosfer", "suasana"],
    "pemandangan": ["pemandangan", "view", "indah", "cantik", "gunung", "bukit", "danau",
                    "telaga", "sunrise", "sunset", "bintang", "milky", "alam", "landscape",
                    "panorama", "kabut", "hijau", "alam terbuka"],
    "akses jalan": ["jalan", "akses", "jalur", "medan", "tanjakan", "licin", "rusak",
                    "jauh", "dekat", "mudah", "sulit", "naik", "menanjak", "ekstrim"],
    "fasilitas":   ["fasilitas", "toilet", "wc", "kamar mandi", "air", "listrik", "warung",
                    "mushola", "masjid", "parkir", "tenda", "kompor", "stop kontak", "wifi"],
    "kebersihan":  ["bersih", "kotor", "sampah", "kebersihan", "kumuh", "terawat", "jorok"],
    "keamanan":    ["aman", "keamanan", "bahaya", "berbahaya", "penjagaan", "selamat"],
    "harga":       ["harga", "tiket", "biaya", "mahal", "murah", "terjangkau", "worth",
                    "bayar", "gratis", "ekonomis", "hemat", "budget"],
    "owner ramah": ["ramah", "pengelola", "pemilik", "staff", "pelayanan", "friendly"],
}

class AbsaService:
    def __init__(self):
        self._pipeline = None
        self._loaded = False

    def load(self):
        """Memuat model ABSA (joblib) ke memori."""
        print(f"[AbsaService] Loading ABSA model dari {ABSA_MODEL_PATH.name}...")
        try:
            self._pipeline = joblib.load(str(ABSA_MODEL_PATH))
            self._loaded = True
            print("[AbsaService] [OK] Model ABSA berhasil dimuat.")
        except Exception as e:
            print(f"[AbsaService] [ERROR] Gagal memuat model: {e}")

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def detect_aspects_and_keywords(self, review_text: str) -> dict:
        """
        Mendeteksi aspek apa saja yang ada di teks berdasarkan keyword,
        dan mengembalikan list kata kunci yang ditemukan per aspek.
        """
        review_lower = review_text.lower()
        detected = {}
        for aspek, keywords in ASPEK_KEYWORDS.items():
            found_kws = [kw for kw in keywords if kw in review_lower]
            if found_kws:
                detected[aspek] = found_kws
        return detected

    def predict(self, review_text: str) -> list:
        """
        Menerima teks ulasan, mendeteksi aspek, lalu memprediksi sentimen tiap aspek.
        Mengembalikan list of dict berisi hasil prediksi dan kata kunci.
        """
        if not self._loaded or not self._pipeline:
            raise RuntimeError("Model ABSA belum dimuat. Pastikan server sudah siap.")

        detected = self.detect_aspects_and_keywords(review_text)
        
        # Jika tidak ada aspek terdeteksi, default ke 'suasana'
        if not detected:
            detected = {"suasana": []}

        results = []
        for aspek, kws in detected.items():
            df = pd.DataFrame({'Text': [review_text], 'Aspek': [aspek]})
            # Prediksi pipeline
            pred = self._pipeline.predict(df)[0]
            
            results.append({
                "aspek": aspek,
                "sentimen": pred,
                "kata_kunci": kws
            })

        return results

# Singleton instance
absa_service = AbsaService()
