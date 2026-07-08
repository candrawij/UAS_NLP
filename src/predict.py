"""
src/predict.py
CLI Prediction Script untuk Aspect-Based Sentiment Analysis (ABSA) 
dan Named Entity Recognition (NER) menggunakan model tersimpan.
"""
import sys
import argparse
from pathlib import Path
import joblib
import pandas as pd

# Setup path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / 'src'))

from ner_entity_extractor import RuleBasedNER
from utils import clean_text_simple

# Aspect Keywords for ABSA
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

def detect_aspects(text: str) -> dict:
    text_lower = text.lower()
    detected = {}
    for aspek, keywords in ASPEK_KEYWORDS.items():
        found = [kw for kw in keywords if kw in text_lower]
        if found:
            detected[aspek] = found
    return detected if detected else {"suasana": []}

def run_predictions(text: str, mode: str):
    print("=" * 60)
    print(f"INPUT TEKS : \"{text}\"")
    print("=" * 60)

    # 1. ABSA Prediction
    if mode in ["absa", "both"]:
        print("\n--- [ABSA Prediction] ---")
        model_path = BASE_DIR / 'models' / 'absa_model.joblib'
        if not model_path.exists():
            print(f"Error: Model ABSA tidak ditemukan di {model_path}. Silakan train dulu.")
        else:
            try:
                pipeline = joblib.load(str(model_path))
                aspects = detect_aspects(text)
                for aspek, kws in aspects.items():
                    df = pd.DataFrame({'Text': [text], 'Aspek': [aspek]})
                    pred = pipeline.predict(df)[0]
                    kw_str = ", ".join(kws) if kws else "none"
                    print(f"  • Aspek: {aspek:<12} | Sentimen: {pred.upper():<8} | Kata Kunci: {kw_str}")
            except Exception as e:
                print(f"  Gagal memproses ABSA: {e}")

    # 2. NER Prediction
    if mode in ["ner", "both"]:
        print("\n--- [NER Entity Extraction] ---")
        model_path = BASE_DIR / 'models' / 'ner_model.joblib'
        if not model_path.exists():
            print(f"Warning: Model NER joblib tidak ditemukan di {model_path}, inisialisasi default...")
            ner = RuleBasedNER()
        else:
            try:
                # RuleBasedNER load
                ner = RuleBasedNER.load(model_path)
            except Exception as e:
                print(f"  Gagal memuat NER model, fallback ke inisialisasi default. Error: {e}")
                ner = RuleBasedNER()
        
        entities = ner.predict(text)
        if entities:
            for ent in entities:
                print(f"  • [{ent['label']}] \"{ent['text']}\" (index: {ent['start']}-{ent['end']})")
        else:
            print("  (tidak ada entitas terdeteksi)")

        print("\n--- [BIO Token-level Output] ---")
        bio_result = ner.predict_bio(text)
        for tok, lbl in bio_result:
            if lbl != 'O':
                print(f"  {tok:<15} -> {lbl}")
            else:
                print(f"  {tok:<15} -> O")
    print("=" * 60)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="CLI Prediction Tool UAS NLP")
    parser.add_argument('--text', type=str, required=True, help="Teks ulasan yang akan diprediksi")
    parser.add_argument('--mode', type=str, choices=['absa', 'ner', 'both'], default='both', help="Mode prediksi: absa, ner, atau both")
    
    args = parser.parse_args()
    run_predictions(args.text, args.mode)
