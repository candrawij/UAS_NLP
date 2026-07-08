"""
Modul 1 — Preprocessing
========================
Membersihkan Teks_Mentah, LEFT JOIN dengan info_tempat.csv,
parse Price_Items & Facilities, dan hitung agregat per tempat.

Output: data/processed/reviews_clean.csv
"""

import re
import json
import pandas as pd
from pathlib import Path
from typing import Optional

# ── Coba import ftfy; fallback ke regex saja ──────────────────────────────
try:
    import ftfy
    FTFY_AVAILABLE = True
except ImportError:
    FTFY_AVAILABLE = False
    print("[WARNING] ftfy tidak tersedia, gunakan regex saja untuk cleaning.")

# ── Path ──────────────────────────────────────────────────────────────────
BASE_DIR     = Path(__file__).resolve().parent.parent
CORPUS_PATH  = BASE_DIR / "data" / "raw" / "corpus_master.csv"
INFO_PATH    = BASE_DIR / "data" / "raw" / "info_tempat.csv"
OUTPUT_DIR   = BASE_DIR / "data" / "processed"
OUTPUT_PATH  = OUTPUT_DIR / "reviews_clean.csv"


# ─────────────────────────────────────────────────────────────────────────
# Fungsi Cleaning Teks
# ─────────────────────────────────────────────────────────────────────────

def fix_encoding(text: str) -> str:
    """Perbaiki encoding rusak dengan ftfy (jika tersedia) atau regex."""
    if not isinstance(text, str):
        return ""
    if FTFY_AVAILABLE:
        text = ftfy.fix_text(text)
    # Hapus sisa karakter latin-1 yang salah decode (ð, â, €, ‹, dll)
    text = re.sub(r'[ðŸ\x80-\x9fâ€™â€œ]+', '', text)
    return text


def remove_urls(text: str) -> str:
    """Hapus URL (http/https)."""
    return re.sub(r'https?://\S+', '', text)


def remove_emoji(text: str) -> str:
    """Hapus emoji dan karakter non-printable di luar ASCII + Latin."""
    # Hapus blok emoji Unicode
    emoji_pattern = re.compile(
        "["
        u"\U0001F600-\U0001F64F"  # emoticons
        u"\U0001F300-\U0001F5FF"  # symbols & pictographs
        u"\U0001F680-\U0001F6FF"  # transport & map
        u"\U0001F1E0-\U0001F1FF"  # flags
        u"\U00002702-\U000027B0"
        u"\U000024C2-\U0001F251"
        u"\U0001f926-\U0001f937"
        u"\U00010000-\U0010ffff"
        u"\u2640-\u2642"
        u"\u2600-\u2B55"
        u"\u200d"
        u"\u23cf"
        u"\u23e9"
        u"\u231a"
        u"\ufe0f"
        u"\u3030"
        "]+",
        flags=re.UNICODE,
    )
    return emoji_pattern.sub('', text)


def clean_text(text: str) -> str:
    """Pipeline cleaning lengkap."""
    if not isinstance(text, str) or pd.isna(text):
        return ""
    text = fix_encoding(text)
    text = remove_urls(text)
    text = remove_emoji(text)
    # Hapus karakter non-printable dan kontrol
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    # Normalisasi whitespace (multiple spaces, tabs, newlines)
    text = re.sub(r'\s+', ' ', text)
    # Hapus titik-titik berlebih dan elipsis yang aneh
    text = re.sub(r'\.{4,}', '...', text)
    return text.strip()


def count_words(text: str) -> int:
    """Hitung jumlah kata dalam teks."""
    if not isinstance(text, str):
        return 0
    return len(text.split())


# ─────────────────────────────────────────────────────────────────────────
# Parse Metadata
# ─────────────────────────────────────────────────────────────────────────

def parse_price_items(raw: object) -> list:
    """Parse kolom Price_Items dari JSON string ke list of dict."""
    if pd.isna(raw) or raw == '' or raw == '[]':
        return []
    if isinstance(raw, list):
        return raw
    try:
        result = json.loads(str(raw))
        return result if isinstance(result, list) else []
    except (json.JSONDecodeError, TypeError):
        return []


def parse_facilities(raw: object) -> list:
    """Parse kolom Facilities dari string pipe-separated ke list."""
    if pd.isna(raw) or raw == '':
        return []
    items = [item.strip() for item in str(raw).split('|')]
    return [item for item in items if item]


# ─────────────────────────────────────────────────────────────────────────
# Main Preprocessing
# ─────────────────────────────────────────────────────────────────────────

def run_preprocessing(
    corpus_path: Path = CORPUS_PATH,
    info_path:   Path = INFO_PATH,
    output_path: Path = OUTPUT_PATH,
    min_words:   int  = 10,
    verbose:     bool = True,
) -> pd.DataFrame:
    """
    Jalankan seluruh pipeline preprocessing.

    Returns:
        DataFrame hasil preprocessing yang sudah dibersihkan.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # ── 1. Load corpus ────────────────────────────────────────────────────
    if verbose:
        print(f"[1/6] Loading corpus dari {corpus_path} ...")
    corpus = pd.read_csv(corpus_path, encoding='utf-8')
    
    # [ADAPTASI] Map kolom dataset baru (29 kolom) ke format yang diharapkan pipeline
    col_mapping = {
        'nama_tempat': 'Nama_Tempat',
        'teks_mentah': 'Teks_Mentah',
        'rating_ulasan': 'Rating_Teks',
        'kabupaten': 'Lokasi',
        'tanggal_publikasi': 'Waktu'
    }
    corpus.rename(columns=lambda x: col_mapping.get(x, x), inplace=True)
    
    if 'Doc_ID' not in corpus.columns:
        corpus['Doc_ID'] = [f"DOC_{str(i).zfill(5)}" for i in range(1, len(corpus) + 1)]

    if verbose:
        print(f"      Loaded {len(corpus):,} baris, {corpus['Nama_Tempat'].nunique()} tempat unik.")

    # Rename kolom Rating → Rating_Teks agar konsisten dengan PRD
    if 'Rating' in corpus.columns and 'Rating_Teks' not in corpus.columns:
        corpus.rename(columns={'Rating': 'Rating_Teks'}, inplace=True)
        


    # ── 2. Clean teks ─────────────────────────────────────────────────────
    if verbose:
        print("[2/6] Membersihkan Teks_Mentah ...")
    corpus['Teks_Bersih'] = corpus['Teks_Mentah'].apply(clean_text)

    # ── 3. Filter ulasan pendek ───────────────────────────────────────────
    before = len(corpus)
    corpus['word_count'] = corpus['Teks_Bersih'].apply(count_words)
    corpus = corpus[corpus['word_count'] >= min_words].copy()
    corpus.drop(columns=['word_count'], inplace=True)
    after = len(corpus)
    if verbose:
        print(f"[3/6] Filter ulasan < {min_words} kata: {before:,} → {after:,} (dihapus {before-after:,})")

    # ── 4. Load info_tempat & LEFT JOIN ───────────────────────────────────
    if verbose:
        print(f"[4/6] Loading info_tempat dari {info_path} ...")
    info = pd.read_csv(info_path, encoding='utf-8')
    if verbose:
        print(f"      Loaded {len(info):,} entri metadata.")

    # Hanya ambil kolom yang dibutuhkan dari info_tempat
    info_cols = ['Nama_Tempat', 'Photo_URL', 'Gmaps_Link', 'Waktu_Buka', 'Price_Items', 'Facilities']
    info = info[[c for c in info_cols if c in info.columns]]

    # LEFT JOIN
    merged = corpus.merge(info, on='Nama_Tempat', how='left')
    if verbose:
        n_with_meta = merged['Photo_URL'].notna().sum()
        print(f"      JOIN selesai. {n_with_meta:,} ulasan punya metadata tempat.")

    # ── 5. Parse Price_Items & Facilities ────────────────────────────────
    if verbose:
        print("[5/6] Parsing Price_Items dan Facilities ...")
    if 'Price_Items' in merged.columns:
        merged['Price_Items_Parsed'] = merged['Price_Items'].apply(parse_price_items)
    else:
        merged['Price_Items_Parsed'] = [[] for _ in range(len(merged))]

    if 'Facilities' in merged.columns:
        merged['Facilities_Parsed'] = merged['Facilities'].apply(parse_facilities)
    else:
        merged['Facilities_Parsed'] = [[] for _ in range(len(merged))]

    # ── 6. Hitung agregat per tempat ──────────────────────────────────────
    if verbose:
        print("[6/6] Menghitung agregat per tempat ...")
    agg = (
        merged.groupby('Nama_Tempat')
        .agg(
            rating_rata2=('Rating_Teks', 'mean'),
            jumlah_ulasan=('Doc_ID', 'count'),
        )
        .round({'rating_rata2': 4})
        .reset_index()
    )
    merged = merged.merge(agg, on='Nama_Tempat', how='left')

    # ── Susun kolom output ────────────────────────────────────────────────
    output_cols = [
        'Doc_ID', 'Nama_Tempat', 'Lokasi', 'Rating_Teks', 'Teks_Bersih',
        'Waktu', 'Photo_URL', 'Gmaps_Link',
        'Price_Items_Parsed', 'Facilities_Parsed',
        'rating_rata2', 'jumlah_ulasan',
    ]
    output_cols = [c for c in output_cols if c in merged.columns]
    result = merged[output_cols].copy()

    # Simpan
    result.to_csv(output_path, index=False, encoding='utf-8')
    if verbose:
        print(f"\n✅ Selesai! Output disimpan ke: {output_path}")
        print(f"   Total ulasan bersih : {len(result):,}")
        print(f"   Total tempat unik   : {result['Nama_Tempat'].nunique()}")
        print(f"   Rating rata-rata    : {result['Rating_Teks'].mean():.2f}")

    return result


# ─────────────────────────────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    run_preprocessing()
