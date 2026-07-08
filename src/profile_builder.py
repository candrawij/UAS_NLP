"""
Modul 3 — Profile Builder
==========================
Agregasi hasil tagging per Nama_Tempat untuk membangun profil
semantik setiap tempat kemah, termasuk skor per aspek dan teks_profil.

Output: data/processed/place_profiles.json
"""

import json
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional

# ── Path ──────────────────────────────────────────────────────────────────
BASE_DIR       = Path(__file__).resolve().parent.parent
TAGGED_PATH    = BASE_DIR / "data" / "processed" / "reviews_tagged.csv"
ASPEK_PATH     = BASE_DIR / "data" / "processed" / "aspek_final.json"
OUTPUT_PATH    = BASE_DIR / "data" / "processed" / "place_profiles.json"


# ─────────────────────────────────────────────────────────────────────────
# Hitung Skor Aspek
# ─────────────────────────────────────────────────────────────────────────

def compute_aspek_profil(group: pd.DataFrame, aspek_list: list) -> dict:
    """
    Hitung profil aspek untuk satu tempat dari semua ulasannya.

    Formula skor: positif / (positif + negatif)
    Jika frekuensi == 0, skor = 0.
    """
    profil = {}
    for aspek in aspek_list:
        frekuensi = 0
        positif   = 0
        negatif   = 0
        netral    = 0

        for _, row in group.iterrows():
            try:
                aspek_row = json.loads(str(row.get('Aspek_Relevan', '[]')))
            except Exception:
                aspek_row = []
            sentimen = str(row.get('Sentimen', 'netral')).lower()

            if aspek in aspek_row:
                frekuensi += 1
                if sentimen == 'positif':
                    positif += 1
                elif sentimen == 'negatif':
                    negatif += 1
                else:
                    netral += 1

        # Skor: positif / (positif + negatif), ignore netral
        if (positif + negatif) > 0:
            skor = round(positif / (positif + negatif), 4)
        else:
            skor = 0.0

        profil[aspek] = {
            "frekuensi": frekuensi,
            "positif":   positif,
            "negatif":   negatif,
            "netral":    netral,
            "skor":      skor,
        }
    return profil


# ─────────────────────────────────────────────────────────────────────────
# Build Teks Profil
# ─────────────────────────────────────────────────────────────────────────

def build_teks_profil(place: dict) -> str:
    """
    Bangun teks ringkasan tempat kemah untuk embedding.
    Kalimat dibentuk berdasarkan skor dan frekuensi aspek.
    """
    parts = [f"{place['nama_tempat']} di {place['lokasi']}."]
    aspek = place['aspek_profil']

    # Suasana
    a = aspek.get('suasana', {})
    if a.get('frekuensi', 0) > 0:
        tone = "tenang dan nyaman" if a['skor'] > 0.6 else "cukup ramai"
        parts.append(f"Suasana {tone}.")

    # Pemandangan
    a = aspek.get('pemandangan', {})
    if a.get('frekuensi', 0) > 0:
        tone = "sangat indah" if a['skor'] > 0.8 else "cukup baik"
        parts.append(f"Pemandangan {tone}.")

    # Akses jalan
    a = aspek.get('akses jalan', {})
    if a.get('frekuensi', 0) > 0:
        tone = "mudah dijangkau" if a['skor'] > 0.6 else "cukup sulit dan menantang"
        parts.append(f"Akses jalan {tone}.")

    # Fasilitas
    a = aspek.get('fasilitas', {})
    if a.get('frekuensi', 0) > 0:
        tone = "cukup lengkap" if a['skor'] > 0.7 else "perlu perbaikan"
        parts.append(f"Fasilitas {tone}.")

    # Kebersihan
    a = aspek.get('kebersihan', {})
    if a.get('frekuensi', 0) > 0:
        tone = "terjaga" if a['skor'] > 0.6 else "kurang terjaga"
        parts.append(f"Kebersihan {tone}.")

    # Keamanan
    a = aspek.get('keamanan', {})
    if a.get('frekuensi', 0) > 0:
        tone = "aman" if a['skor'] > 0.6 else "perlu perhatian"
        parts.append(f"Keamanan {tone}.")

    # Harga
    a = aspek.get('harga', {})
    if a.get('frekuensi', 0) > 0:
        tone = "terjangkau" if a['skor'] > 0.6 else "cukup mahal"
        parts.append(f"Harga {tone}.")

    # Kapasitas
    a = aspek.get('kapasitas', {})
    if a.get('frekuensi', 0) > 0:
        tone = "luas" if a['skor'] > 0.6 else "terbatas"
        parts.append(f"Kapasitas area {tone}.")

    # Fasilitas tersedia (dari metadata)
    facilities = place.get('facilities', [])
    if facilities:
        parts.append(f"Fasilitas tersedia: {', '.join(facilities[:6])}.")

    # Harga tiket (dari metadata)
    price_items = place.get('price_items', [])
    tiket = [p for p in price_items if p.get('kategori') == 'biaya wajib']
    if tiket:
        tiket_masuk = [p for p in tiket if 'tiket masuk' in p.get('item', '').lower()]
        if tiket_masuk:
            harga = tiket_masuk[0].get('harga', 0)
            parts.append(f"Tiket masuk sekitar Rp{harga:,}.")

    return " ".join(parts)


# ─────────────────────────────────────────────────────────────────────────
# Parse kolom list yang disimpan sebagai string
# ─────────────────────────────────────────────────────────────────────────

def safe_parse_list(val) -> list:
    """Parse kolom list yang disimpan sebagai string di CSV."""
    if isinstance(val, list):
        return val
    if pd.isna(val) or val == '' or val == '[]':
        return []
    try:
        result = json.loads(str(val))
        return result if isinstance(result, list) else []
    except Exception:
        return []


# ─────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────

def run_profile_builder(
    tagged_path:  Path = TAGGED_PATH,
    aspek_path:   Path = ASPEK_PATH,
    output_path:  Path = OUTPUT_PATH,
    verbose:      bool = True,
) -> list:
    """
    Bangun profil semantik per tempat kemah.

    Returns:
        List of dict profil tempat.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # ── Load aspek ────────────────────────────────────────────────────────
    with open(aspek_path, 'r', encoding='utf-8') as f:
        aspek_data = json.load(f)
    aspek_list = aspek_data["aspek"]
    if verbose:
        print(f"[Profile] Aspek: {aspek_list}")

    # ── Load tagged reviews ───────────────────────────────────────────────
    df = pd.read_csv(tagged_path, encoding='utf-8')
    if verbose:
        print(f"[Profile] Loaded {len(df):,} ulasan dari {df['Nama_Tempat'].nunique()} tempat")

    # Parse kolom list
    df['Price_Items_Parsed']   = df['Price_Items_Parsed'].apply(safe_parse_list)
    df['Facilities_Parsed']    = df['Facilities_Parsed'].apply(safe_parse_list)

    # ── Bangun profil per tempat ───────────────────────────────────────────
    profiles = []
    places   = df['Nama_Tempat'].unique()
    if verbose:
        print(f"[Profile] Memproses {len(places)} tempat ...")

    for nama_tempat in places:
        group = df[df['Nama_Tempat'] == nama_tempat]

        # Metadata umum
        lokasi       = group['Lokasi'].dropna().iloc[0] if not group['Lokasi'].dropna().empty else ""
        rating_rata2 = round(float(group['Rating_Teks'].mean()), 4)
        jumlah_ulasan = int(group['Rating_Teks'].count())

        # Ambil metadata dari info_tempat (baris pertama yang punya data)
        gmaps_link  = _first_valid(group, 'Gmaps_Link')
        photo_url   = _first_valid(group, 'Photo_URL')

        # Facilities: ambil yang paling sering muncul
        all_facilities = []
        for val in group['Facilities_Parsed']:
            items = safe_parse_list(val) if not isinstance(val, list) else val
            all_facilities.extend(items)
        # Deduplicate, jaga urutan
        facilities = list(dict.fromkeys(all_facilities))

        # Price items: ambil dari baris pertama yang punya data
        price_items = []
        for val in group['Price_Items_Parsed']:
            items = safe_parse_list(val) if not isinstance(val, list) else val
            if items:
                price_items = items
                break

        # Hitung profil aspek
        aspek_profil = compute_aspek_profil(group, aspek_list)

        # Buat profil dict
        profile = {
            "nama_tempat":   nama_tempat,
            "lokasi":        lokasi,
            "rating_rata2":  rating_rata2,
            "jumlah_ulasan": jumlah_ulasan,
            "gmaps_link":    gmaps_link,
            "photo_url":     photo_url,
            "facilities":    facilities,
            "price_items":   price_items,
            "aspek_profil":  aspek_profil,
            "teks_profil":   "",  # diisi setelah
        }

        # Build teks_profil
        profile["teks_profil"] = build_teks_profil(profile)
        profiles.append(profile)

    # Urutkan berdasarkan rating rata-rata (desc)
    profiles.sort(key=lambda x: (-x['rating_rata2'], -x['jumlah_ulasan']))

    # ── Simpan ────────────────────────────────────────────────────────────
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)

    if verbose:
        print(f"\n✅ Place profiles disimpan ke: {output_path}")
        print(f"   Total tempat: {len(profiles)}")
        _print_top_places(profiles)

    return profiles


def _first_valid(group: pd.DataFrame, col: str) -> str:
    """Ambil nilai pertama yang tidak NaN dari kolom."""
    if col not in group.columns:
        return ""
    valid = group[col].dropna()
    return str(valid.iloc[0]) if not valid.empty else ""


def _print_top_places(profiles: list, top_n: int = 5) -> None:
    """Print top N tempat berdasarkan rating."""
    print(f"\n🏕️  Top {top_n} Tempat (berdasarkan rating):")
    for i, p in enumerate(profiles[:top_n]):
        aspek_aktif = [a for a, v in p['aspek_profil'].items() if v['frekuensi'] > 0]
        print(f"   {i+1}. {p['nama_tempat']}")
        print(f"      Rating: {p['rating_rata2']:.2f} | Ulasan: {p['jumlah_ulasan']} | Lokasi: {p['lokasi']}")
        print(f"      Aspek aktif: {aspek_aktif}")
        print(f"      Profil: {p['teks_profil'][:100]}...")


# ─────────────────────────────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    run_profile_builder()
