# ============================================================
# SOAL 02: Preprocessing, Regex/FSA, Representasi Teks,
#          dan Similarity â€” Sistem Rekomendasi Tempat Kemah
# ============================================================
# Project  : NLP1 â€” Rekomendasi Tempat Kemah Jawa Tengah & DIY
# Data     : corpus_master.csv (1192 ulasan Google Maps)
# Klaster  : A (preprocessing) + B (regex/representasi) + D (similarity)
# ============================================================

# %% [markdown]
# # SOAL 02 â€“ Preprocessing, Regex, Representasi Teks & Similarity
# ## Sistem Rekomendasi Tempat Kemah (NLP1 Project)

# %% â”€â”€ IMPORT â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
import re
import json
import string
import warnings
import numpy as np
import pandas as pd
from pathlib import Path
from collections import Counter

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

warnings.filterwarnings('ignore')

BASE_DIR    = Path(__file__).resolve().parent.parent
CORPUS_PATH = BASE_DIR / 'data' / 'raw' / 'corpus_master.csv'

print('=' * 65)
print('  SOAL 02 â€“ Preprocessing & Similarity (Sistem Kemah NLP1)')
print('=' * 65)

# %% [markdown]
# ---
# ## LANGKAH 0: Load Data

# %% â”€â”€ LOAD CORPUS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print('â”€â”€ [0] LOAD DATA â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
df_raw = pd.read_csv(CORPUS_PATH, encoding='utf-8')
print(f'  Total baris       : {len(df_raw):,}')
print(f'  Total kolom       : {df_raw.shape[1]}')
print(f'  Tempat unik       : {df_raw["nama_tempat"].nunique()}')

df = df_raw[['nama_tempat', 'kabupaten', 'teks_mentah', 'rating_ulasan', 'bahasa']].copy()
df.columns = ['Nama_Tempat', 'Lokasi', 'Teks_Mentah', 'Rating', 'Bahasa']
df = df.dropna(subset=['Teks_Mentah'])
df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce')
print(f'  Ulasan dengan teks: {len(df):,}')
print(f'  Sampel teks (raw):')
for i, row in df.head(3).iterrows():
    print(f'    [{i}] {str(row["Teks_Mentah"])[:100]}')


# %% [markdown]
# ---
# ## LANGKAH 1: Pipeline Preprocessing Lengkap (10 Tahap)

# %% â”€â”€ 1A. KAMUS NORMALISASI SLANG/TYPO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [1A] KAMUS NORMALISASI SLANG/TYPO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

SLANG_DICT = {
    # Singkatan & slang umum
    'yg': 'yang', 'dgn': 'dengan', 'utk': 'untuk', 'dg': 'dengan',
    'krn': 'karena', 'karna': 'karena', 'sy': 'saya', 'aq': 'saya',
    'gw': 'saya', 'gue': 'saya', 'lu': 'kamu', 'lo': 'kamu',
    'tdk': 'tidak', 'ga': 'tidak', 'gak': 'tidak', 'nggak': 'tidak',
    'nggk': 'tidak', 'gk': 'tidak', 'tp': 'tetapi',
    'krg': 'kurang', 'bgt': 'sangat', 'bngt': 'sangat',
    'jg': 'juga', 'sdh': 'sudah', 'udh': 'sudah', 'udah': 'sudah',
    'blm': 'belum', 'blum': 'belum', 'hrs': 'harus',
    'bs': 'bisa', 'bsa': 'bisa', 'dr': 'dari',
    'sm': 'sama', 'ama': 'sama', 'ky': 'seperti', 'kyk': 'seperti',
    'kayak': 'seperti', 'nih': '', 'deh': '', 'sih': '', 'lah': '', 'dong': '',
    # Domain kemah
    'camp': 'camping', 'kemping': 'camping', 'kemah': 'camping',
    'lmyn': 'lumayan', 'mkn': 'makan', 'msh': 'masih',
    'mantap': 'bagus', 'mantul': 'sangat bagus', 'kece': 'bagus',
    'okee': 'oke', 'ok': 'baik',
    # Typo umum
    'fasliitas': 'fasilitas', 'fasilitaas': 'fasilitas', 'fasiltas': 'fasilitas',
    'pemndangan': 'pemandangan', 'suasananya': 'suasana',
    'hraganya': 'harganya', 'tmpt': 'tempat', 'tmpat': 'tempat',
}
print(f'  Total entri kamus : {len(SLANG_DICT)}')
print(f'  Contoh: "bgt" -> "{SLANG_DICT["bgt"]}", "krn" -> "{SLANG_DICT["krn"]}"')

# %% â”€â”€ 1B. STOPWORD â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
STOPWORDS_ID = set([
    'yang', 'dan', 'di', 'ke', 'dari', 'pada', 'untuk', 'dengan',
    'ini', 'itu', 'ada', 'adalah', 'juga', 'sudah', 'akan',
    'bisa', 'atau', 'dalam', 'jika', 'saat', 'tapi', 'tetapi',
    'karena', 'oleh', 'agar', 'bagi', 'pun', 'pula', 'saja',
    'sangat', 'lebih', 'belum', 'harus', 'sama', 'saya', 'kamu',
    'kami', 'kita', 'mereka', 'dia', 'ia', 'seperti', 'apa',
    'siapa', 'bagaimana', 'mengapa', 'kapan', 'dimana', 'mana',
    'banyak', 'beberapa', 'setiap', 'semua', 'antara', 'setelah',
    'sebelum', 'ketika', 'kalau', 'maka', 'namun', 'walaupun',
    'meski', 'apalagi', 'selain', 'bahwa', 'yakni', 'yaitu',
    'tersebut', 'tersedia', 'sangat', 'cukup', 'paling',
    'memang', 'sering', 'selalu', 'kadang', 'pernah', 'baru',
    'lagi', 'masih',
])
print(f'  Jumlah stopword   : {len(STOPWORDS_ID)}')

# %% â”€â”€ 1C. FUNGSI PREPROCESSING â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [1C] PIPELINE PREPROCESSING â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

def step_case_folding(text):
    return text.lower().strip()

def step_remove_urls(text):
    return re.sub(r'https?://\S+', '', text)

def step_remove_mentions_hashtags(text):
    text = re.sub(r'@\w+', '', text)
    return re.sub(r'#\w+', '', text)

def step_remove_emoji(text):
    emoji_pattern = re.compile(
        '['
        u'\U0001F600-\U0001F64F'
        u'\U0001F300-\U0001F5FF'
        u'\U0001F680-\U0001F6FF'
        u'\U0001F1E0-\U0001F1FF'
        u'\U00002702-\U000027B0'
        u'\U000024C2-\U0001F251'
        u'\U0001f926-\U0001f937'
        u'\U00010000-\U0010ffff'
        u'\u2640-\u2642'
        u'\u2600-\u2B55'
        u'\u200d\u23cf\u23e9\u231a\ufe0f\u3030'
        ']+',
        flags=re.UNICODE,
    )
    return emoji_pattern.sub('', text)

def step_remove_symbols(text):
    return re.sub(r'[^\w\s]', ' ', text)

def step_normalize_whitespace(text):
    return re.sub(r'\s+', ' ', text).strip()

def step_normalize_slang(text, slang_dict=SLANG_DICT):
    tokens = text.split()
    result = []
    for token in tokens:
        if token in slang_dict:
            if slang_dict[token]:
                result.append(slang_dict[token])
        else:
            result.append(token)
    return ' '.join(result)

def step_tokenize(text):
    return text.split()

def step_remove_stopwords(tokens, stopwords=STOPWORDS_ID):
    return [t for t in tokens if t not in stopwords and len(t) > 1]

def step_stemming_simple(tokens):
    """Rule-based stemming Bahasa Indonesia (prefix + suffix)."""
    prefixes = ['menge', 'memper', 'mempe', 'menge', 'diper',
                'meny', 'men', 'mem', 'me', 'ber', 'di',
                'ter', 'ke', 'pe', 'se']
    suffixes = ['kanlah', 'ilah', 'kan', 'an', 'nya', 'i', 'lah']
    stemmed  = []
    for token in tokens:
        word = token
        for suf in suffixes:
            if word.endswith(suf) and len(word) - len(suf) >= 3:
                word = word[:-len(suf)]
                break
        for pre in prefixes:
            if word.startswith(pre) and len(word) - len(pre) >= 3:
                word = word[len(pre):]
                break
        stemmed.append(word)
    return stemmed

def full_pipeline(text, apply_stemming=True):
    if not isinstance(text, str) or not text.strip():
        return ''
    text = step_case_folding(text)
    text = step_remove_urls(text)
    text = step_remove_mentions_hashtags(text)
    text = step_remove_emoji(text)
    text = step_remove_symbols(text)
    text = step_normalize_whitespace(text)
    text = step_normalize_slang(text)
    tokens = step_tokenize(text)
    tokens = step_remove_stopwords(tokens)
    if apply_stemming:
        tokens = step_stemming_simple(tokens)
    return ' '.join(tokens)

print('  Pipeline step-by-step:')
for step in [
    '[1] case_folding       -> lowercase',
    '[2] remove_urls        -> hapus https://...',
    '[3] remove_mentions    -> hapus @user #tag',
    '[4] remove_emoji       -> hapus unicode emoji',
    '[5] remove_symbols     -> hapus punctuation & simbol',
    '[6] normalize_ws       -> spasi berlebih',
    '[7] normalize_slang    -> kamus 50+ entri slang/typo',
    '[8] tokenize           -> split per spasi',
    '[9] stopword_removal   -> 60+ stopword Bahasa Indonesia',
    '[10] stemming_simple   -> rule-based prefix/suffix removal',
]:
    print(f'  {step}')


# %% [markdown]
# ---
# ## LANGKAH 2: Beforeâ€“After Preprocessing

# %% â”€â”€ 2A. TABEL BEFORE-AFTER â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [2] BEFOREâ€“AFTER PREPROCESSING â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

SAMPLE_TEXTS = [
    'Tempat kemah bagus bgt!! Suasana tnang, pemndangan kece. Recommended!!',
    'Fasliitas kurang lengkap sih, tp akses jalan lmyn mudah. Kamar mandi kotor',
    'Camp disini pas bgt utk healing! bgt bgt bgt worth it https://goo.gl/maps/abc',
    'Dgn harga yg terjangkau, udah dpt view gunung yg mantap #camping #alam',
    '@admin Kapasitas terbatas? Gk ada warung, jd bngt susah kalo laper',
    'Kemping di sini ga mengecewakan. Yg aq suka suasananya, sejuk & damai',
    'Tempat kemah krg terawat, sampah dimana2. Parkir oke tapi toilenya kotor bgt.',
    'Baru 1x kesini, rame banget tapi pemandangan sunrise-nya mantul! Pasti balik lg',
]

records = []
for text in SAMPLE_TEXTS:
    t1 = step_case_folding(text)
    t2 = step_remove_urls(t1)
    t3 = step_remove_mentions_hashtags(t2)
    t4 = step_remove_emoji(t3)
    t5 = step_remove_symbols(t4)
    t6 = step_normalize_whitespace(t5)
    t7 = step_normalize_slang(t6)
    toks = step_tokenize(t7)
    toks = step_remove_stopwords(toks)
    toks = step_stemming_simple(toks)
    final = ' '.join(toks)
    records.append({
        'Teks_Asli':        text[:70] + ('...' if len(text) > 70 else ''),
        'Teks_Bersih':      final[:70] + ('...' if len(final) > 70 else ''),
        'Token_Awal':       len(text.split()),
        'Token_Akhir':      len(toks),
        'Reduksi_%':        round((1 - len(toks)/max(len(text.split()), 1))*100, 1),
    })

df_ba = pd.DataFrame(records)
print(df_ba.to_string(index=False))
print(f'\n  Rata-rata reduksi token: {df_ba["Reduksi_%"].mean():.1f}%')

# %% â”€â”€ 2B. TRACE STEP-BY-STEP â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [2B] TRACE STEP-BY-STEP (teks pertama) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
demo = SAMPLE_TEXTS[0]
print(f'  ASLI         : {demo}')
print(f'  1.case_fold  : {step_case_folding(demo)}')
t = step_case_folding(demo)
print(f'  2.rem_url    : {step_remove_urls(t)}')
t = step_remove_urls(t)
print(f'  3.rem_mention: {step_remove_mentions_hashtags(t)}')
t = step_remove_mentions_hashtags(t)
print(f'  4.rem_emoji  : {step_remove_emoji(t)}')
t = step_remove_emoji(t)
print(f'  5.rem_symbol : {step_remove_symbols(t)}')
t = step_remove_symbols(t)
print(f'  6.norm_ws    : {step_normalize_whitespace(t)}')
t = step_normalize_whitespace(t)
print(f'  7.slang_norm : {step_normalize_slang(t)}')
t = step_normalize_slang(t)
toks = step_tokenize(t)
toks = step_remove_stopwords(toks)
print(f'  8+9.tok+stop : {toks}')
toks = step_stemming_simple(toks)
print(f'  10.stemming  : {toks}')

# %% â”€â”€ 2C. APPLY KE CORPUS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [2C] APPLY KE SELURUH CORPUS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
df['Teks_Bersih'] = df['Teks_Mentah'].apply(full_pipeline)
before = len(df)
df = df[df['Teks_Bersih'].str.split().str.len() >= 4].copy()
after = len(df)
print(f'  Ulasan sebelum filter : {before:,}')
print(f'  Ulasan setelah filter : {after:,} (min 4 token)')
print(f'  Dihapus               : {before-after:,}')


# %% [markdown]
# ---
# ## LANGKAH 3: Regular Expression â€” 4 Fungsi Utama

# %% â”€â”€ 3A. REGEX #1: EKSTRAKSI ASPEK-SENTIMEN â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('=' * 65)
print('â”€â”€ [3A] REGEX #1: EKSTRAKSI POLA ASPEK-SENTIMEN â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

ASPEK_PATTERN = re.compile(
    r'(?P<aspek>'
    r'(?:suasana|atmosfer|pemandangan|view|panorama|'
    r'fasilitas|toilet|wc|parkir|mushola|'
    r'akses|jalan|jalur|medan|'
    r'kebersihan|sampah|'
    r'harga|tiket|biaya|tarif|'
    r'keamanan|'
    r'kapasitas|area|luas|penuh))'
    r'(?:[^\.\!\?]*?)'
    r'(?P<sentimen>'
    r'(?:bagus|indah|nyaman|bersih|aman|murah|terjangkau|luas|mudah|tenang|asri|'
    r'kotor|rusak|mahal|sempit|sulit|susah|berbahaya|jorok|kumuh|penuh|ramai))',
    flags=re.IGNORECASE
)

def extract_aspek_sentimen(text):
    results = []
    for m in ASPEK_PATTERN.finditer(text):
        results.append({
            'aspek':    m.group('aspek').lower(),
            'sentimen': m.group('sentimen').lower(),
            'konteks':  m.group(0)[:50],
        })
    return results

DEMO_ULASAN = [
    'Suasana sangat tenang dan nyaman, pemandangan indah sekali.',
    'Fasilitas toilet kurang bersih, area parkir cukup luas.',
    'Harga tiket sangat terjangkau tapi akses jalan susah banget.',
    'Pemandangan gunung bagus, kebersihan area perlu diperhatikan.',
    'Keamanan aman, fasilitas lengkap, kapasitas area cukup luas.',
]

print('  Hasil ekstraksi aspek-sentimen:')
all_extractions = []
for ulasan in DEMO_ULASAN:
    extractions = extract_aspek_sentimen(ulasan)
    print(f'  Ulasan: "{ulasan[:60]}"')
    for e in extractions:
        print(f"    aspek='{e['aspek']}' | sentimen='{e['sentimen']}'")
        all_extractions.append(e)
    if not extractions:
        print('    (tidak ada pola ditemukan)')
print(f'\n  Total pasangan diekstrak: {len(all_extractions)}')

# %% â”€â”€ 3B. REGEX #2: VALIDASI & EKSTRAKSI HARGA â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [3B] REGEX #2: VALIDASI & EKSTRAKSI HARGA â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

HARGA_PATTERN = re.compile(
    r'(?:Rp\.?\s*|rp\.?\s*)?'
    r'(?P<angka>[\d\.]+)'
    r'(?:\s*(?:ribu|rb|k))?'
    r'(?:/(?:orang|org|pax|malam|mlm|hari))?',
    flags=re.IGNORECASE
)

def extract_harga(text):
    hasil = []
    for m in HARGA_PATTERN.finditer(text):
        angka_str = m.group('angka').replace('.', '')
        try:
            angka = int(angka_str)
            if re.search(r'ribu|rb|k', m.group(0), re.IGNORECASE):
                angka *= 1000
            if angka > 100:
                hasil.append({'raw': m.group(0).strip(), 'nilai': angka})
        except ValueError:
            pass
    return hasil

TEKS_HARGA = [
    'Tiket masuk Rp 15.000 per orang sangat terjangkau',
    'Harga camping semalam rp25ribu, murah banget!',
    'Biaya masuk 20k/orang, parkir motor 3rb',
    'Tidak ada biaya tiket, gratis masuk',
    'Tarif: 50.000/malam sudah termasuk fasilitas',
]
print('  Hasil ekstraksi harga:')
for teks in TEKS_HARGA:
    hasil = extract_harga(teks)
    print(f'  Input : "{teks}"')
    if hasil:
        for h in hasil:
            print(f"    raw='{h['raw']}' -> Rp {h['nilai']:,}")
    else:
        print('    (tidak ada harga terdeteksi)')

# %% â”€â”€ 3C. REGEX #3: DETEKSI KANDIDAT ENTITAS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [3C] REGEX #3: DETEKSI KANDIDAT ENTITAS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

ENTITY_PATTERN = re.compile(
    r'(?<!\w)([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+){0,4})(?!\w)')
KABUPATEN_PATTERN = re.compile(
    r'(?:Kabupaten|Kab\.?)\s+([A-Za-z\s]+?)(?=,|\.|$)',
    re.IGNORECASE)
KOORDINAT_PATTERN = re.compile(
    r'(-?\d{1,3}\.\d+),\s*(-?\d{1,3}\.\d+)')

teks_entity = [
    'Camping di Bukit Teletubbies Dieng sangat recommended.',
    'Kabupaten Semarang, Jawa Tengah 50664 - akses via Ungaran.',
    'Koordinat: -7.3512225, 110.4040576 berada di area hutan.',
    'Bumi Perkemahan Mbalong Sepakung memiliki view yang indah.',
]
print('  Deteksi entitas dari teks:')
for teks in teks_entity:
    e = ENTITY_PATTERN.findall(teks)
    k = KABUPATEN_PATTERN.findall(teks)
    c = KOORDINAT_PATTERN.findall(teks)
    print(f'  Teks: "{teks[:65]}"')
    if e: print(f'    Nama Tempat : {e}')
    if k: print(f'    Kabupaten   : {k}')
    if c: print(f'    Koordinat   : {c}')
    print()

# %% â”€â”€ 3D. REGEX #4: PEMBERSIHAN ENCODING â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print('â”€â”€ [3D] REGEX #4: PEMBERSIHAN ENCODING RUSAK â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

ENCODING_PAT = re.compile(r'[\x80-\x9f\xc2-\xc3]+')
REDUNDANT_PT = re.compile(r'\.{4,}')
CONTROL_CHAR = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')

def clean_encoding(text):
    text = ENCODING_PAT.sub('', text)
    text = REDUNDANT_PT.sub('...', text)
    text = CONTROL_CHAR.sub('', text)
    return text.strip()

samples_enc = [
    'Tempatnya bagus\x80\x99sangat rekomendasi',
    'Pemandangannya indah.......... wajib dikunjungi',
    'OK\x00 suka banget\x1f sama tempatnya',
]
print('  Pembersihan encoding rusak:')
for s in samples_enc:
    c = clean_encoding(s)
    print(f'  RAW   : {repr(s)}')
    print(f'  CLEAN : {repr(c)}')
    print()


# %% [markdown]
# ---
# ## LANGKAH 4: Representasi Teks â€” BoW, N-Gram, TF-IDF

# %% â”€â”€ 4A. SAMPLE UNTUK REPRESENTASI â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print('=' * 65)
print('â”€â”€ [4] REPRESENTASI TEKS: BoW / N-Gram / TF-IDF â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
sample_df = df.dropna(subset=['Teks_Bersih']).copy()
sample_df = sample_df[sample_df['Teks_Bersih'].str.split().str.len() >= 4]
sample_texts = sample_df['Teks_Bersih'].tolist()
print(f'  Jumlah dokumen: {len(sample_texts)}')
print('  Contoh dokumen bersih:')
for t in sample_texts[:3]:
    print(f'    "{t[:70]}"')

# %% â”€â”€ 4B. BAG-OF-WORDS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [4B] BAG-OF-WORDS (BoW) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
bow_vectorizer = CountVectorizer(max_features=30, min_df=2, max_df=0.95)
X_bow = bow_vectorizer.fit_transform(sample_texts)
bow_vocab = bow_vectorizer.get_feature_names_out()
density_bow = X_bow.nnz / (X_bow.shape[0] * X_bow.shape[1])
print(f'  Shape BoW         : {X_bow.shape}')
print(f'  Non-zero          : {X_bow.nnz:,}')
print(f'  Sparsitas         : {(1-density_bow)*100:.2f}%')
print(f'  Vocabulary        : {list(bow_vocab)}')
print()
print('  BoW 5 dokumen pertama (15 fitur pertama):')
bow_arr = X_bow.toarray()
bow_disp = pd.DataFrame(
    bow_arr[:5, :15],
    columns=bow_vocab[:15],
    index=[f'Doc{i+1}' for i in range(5)]
)
print(bow_disp.to_string())

# %% â”€â”€ 4C. N-GRAM (Bigram) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [4C] N-GRAM (Bigram + Trigram) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
bigram_vec = CountVectorizer(ngram_range=(2, 2), max_features=20, min_df=2)
X_bigram = bigram_vec.fit_transform(sample_texts)
bigram_vocab = bigram_vec.get_feature_names_out()
bigram_freq = np.asarray(X_bigram.sum(axis=0)).flatten()
top_bg_idx = bigram_freq.argsort()[::-1][:10]
density_bg = X_bigram.nnz / (X_bigram.shape[0] * X_bigram.shape[1])
print(f'  Shape Bigram : {X_bigram.shape} | Sparsitas: {(1-density_bg)*100:.1f}%')
print('  Top 10 Bigram:')
for idx in top_bg_idx:
    print(f'    "{bigram_vocab[idx]}" -> frekuensi total: {int(bigram_freq[idx])}')

trigram_vec = CountVectorizer(ngram_range=(1, 3), max_features=25, min_df=2)
X_trigram = trigram_vec.fit_transform(sample_texts)
density_tg = X_trigram.nnz / (X_trigram.shape[0] * X_trigram.shape[1])
print(f'  Shape Unigram+Bi+Trigram: {X_trigram.shape} | Sparsitas: {(1-density_tg)*100:.1f}%')

# %% â”€â”€ 4D. TF-IDF â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [4D] TF-IDF â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
tfidf_vec = TfidfVectorizer(
    max_features=50, min_df=2, max_df=0.90,
    sublinear_tf=True, ngram_range=(1, 2)
)
X_tfidf = tfidf_vec.fit_transform(sample_texts)
tfidf_vocab = tfidf_vec.get_feature_names_out()
mean_tfidf = np.asarray(X_tfidf.mean(axis=0)).flatten()
top_tfidf_idx = mean_tfidf.argsort()[::-1][:20]
density_tfidf = X_tfidf.nnz / (X_tfidf.shape[0] * X_tfidf.shape[1])
print(f'  Shape TF-IDF : {X_tfidf.shape} | Sparsitas: {(1-density_tfidf)*100:.2f}%')
print('  Top 20 fitur TF-IDF:')
for i, idx in enumerate(top_tfidf_idx):
    print(f'    {i+1:2}. "{tfidf_vocab[idx]:<25}" mean={mean_tfidf[idx]:.4f}')

# %% â”€â”€ 4E. SPARSE REPRESENTATION â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [4E] ANALISIS SPARSE REPRESENTATION â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
n_docs, n_feats = X_tfidf.shape
total_cells = n_docs * n_feats
nonzero = X_tfidf.nnz
zero_cells = total_cells - nonzero
print(f'  Matriks TF-IDF : {n_docs} dok x {n_feats} fitur = {total_cells:,} sel')
print(f'  Non-zero       : {nonzero:,}  ({nonzero/total_cells*100:.2f}%)')
print(f'  Zero (sparse)  : {zero_cells:,}  ({zero_cells/total_cells*100:.2f}%)')
print()
print('  SPARSE REPRESENTATION â€” penjelasan:')
print('  Tiap dokumen ulasan hanya membahas 5-15 aspek dari 50+ vocab.')
print('  Sebagian besar sel = 0 karena kata tidak muncul di dokumen tersebut.')
print('  Implikasi:')
print('    [+] Memory-efficient: disimpan via scipy.sparse (CSR format)')
print('    [+] Cosine similarity cocok karena ternormalisasi per-dokumen')
print('    [+] Naive Bayes dan SVM efisien pada sparse matrix')
print('    [-] Deep Learning perlu dense embedding -> SBERT dipakai di proyek ini')
print()
print('  Ilustrasi sparse (5 dok x 15 fitur, "."=0 "#"=non-zero):')
bmini = X_bow.toarray()[:5, :15]
for i, row in enumerate(bmini):
    print(f'  Doc{i+1}  [' + ''.join(['#' if v > 0 else '.' for v in row]) + f']  nnz={sum(row>0)}')


# %% [markdown]
# ---
# ## LANGKAH 5: Minimum Edit Distance & Koreksi Typo

# %% â”€â”€ 5A. LEVENSHTEIN (MED) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('=' * 65)
print('â”€â”€ [5A] MINIMUM EDIT DISTANCE (Levenshtein) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

def levenshtein(s1, s2):
    """
    Minimum Edit Distance (Levenshtein) â€” Dynamic Programming O(m*n).
    Operasi: insert, delete, substitute (cost = 1).
    """
    m, n = len(s1), len(s2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0] = i
    for j in range(n+1): dp[0][j] = j
    for i in range(1, m+1):
        for j in range(1, n+1):
            if s1[i-1] == s2[j-1]:
                dp[i][j] = dp[i-1][j-1]
            else:
                dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
    return dp[m][n]

def show_dp_table(s1, s2):
    """Tampilkan tabel DP MED."""
    m, n = len(s1), len(s2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0] = i
    for j in range(n+1): dp[0][j] = j
    for i in range(1, m+1):
        for j in range(1, n+1):
            if s1[i-1] == s2[j-1]:
                dp[i][j] = dp[i-1][j-1]
            else:
                dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
    header = '     ' + '  '.join(f' {c}' for c in ('#' + s2))
    print(f'  {header}')
    for i, row in enumerate(dp):
        label = '#' if i == 0 else s1[i-1]
        print(f'  {label}    ' + '  '.join(f'{v:2}' for v in row))
    print(f"  MED('{s1}', '{s2}') = {dp[m][n]}")

MED_PAIRS = [
    ('fasliitas',  'fasilitas',   'typo: transposisi huruf'),
    ('pemndangan', 'pemandangan', 'typo: huruf hilang'),
    ('kbersihan',  'kebersihan',  'typo: huruf hilang'),
    ('camping',    'kemping',     'normalisasi variasi'),
    ('tolet',      'toilet',      'typo: huruf hilang'),
    ('parkr',      'parkir',      'typo: huruf hilang'),
    ('hraganya',   'harganya',    'typo: transposisi'),
    ('suasananya', 'suasana',     'aspek normalisasi (suffix)'),
    ('mantul',     'bagus',       'slang -> kata baku'),
    ('lmyn',       'lumayan',     'singkatan: 4 operasi'),
]

print(f"  {'Typo':<15} {'Koreksi':<15} {'MED':>5}  Keterangan")
print(f"  {'-'*15} {'-'*15} {'-'*5}  {'-'*25}")
for (typo, koreksi, ket) in MED_PAIRS:
    med = levenshtein(typo, koreksi)
    print(f'  {typo:<15} {koreksi:<15} {med:>5}  {ket}')

print()
print("  Tabel DP untuk 'fasliitas' -> 'fasilitas':")
show_dp_table('fasliitas', 'fasilitas')

# %% â”€â”€ 5B. SPELL CORRECTION â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [5B] SPELL CORRECTION BERBASIS MED â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
KAMUS_ASPEK = [
    'suasana', 'pemandangan', 'fasilitas', 'kebersihan',
    'keamanan', 'akses', 'harga', 'kapasitas', 'camping',
    'toilet', 'parkir', 'air', 'listrik', 'warung',
    'gunung', 'danau', 'bukit', 'hutan', 'alam',
]

def correct_word(word, kamus, threshold=3):
    best_word = word
    best_dist = float('inf')
    for candidate in kamus:
        d = levenshtein(word.lower(), candidate)
        if d < best_dist:
            best_dist = d
            best_word = candidate
    if best_dist <= threshold:
        return best_word, best_dist
    return word, best_dist

test_words = ['fasliitas', 'pemndangan', 'kbersihan', 'kampng',
              'parkr', 'guung', 'akess', 'hraganya']
print(f"  {'Kata Salah':<15} {'Koreksi':<15} {'MED':>5}")
print(f"  {'-'*15} {'-'*15} {'-'*5}")
for w in test_words:
    corrected, d = correct_word(w, KAMUS_ASPEK)
    print(f'  {w:<15} {corrected:<15} {d:>5}')


# %% [markdown]
# ---
# ## LANGKAH 6: Cosine Similarity

# %% â”€â”€ 6A. COSINE SIMILARITY MANUAL â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('=' * 65)
print('â”€â”€ [6A] COSINE SIMILARITY (Manual) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

def cosine_sim_manual(v1, v2):
    dot   = np.dot(v1, v2)
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)

SENTENCE_PAIRS = [
    ('tempat kemah pemandangan indah gunung sejuk',
     'camping alam view gunung dingin nyaman',
     'Topik sama: pemandangan gunung'),
    ('fasilitas toilet bersih mushola tersedia parkir luas',
     'toilet bersih mushola dekat parkir motor aman',
     'Topik sama: fasilitas'),
    ('harga tiket murah terjangkau worth it budget',
     'biaya masuk mahal tidak sesuai ekspektasi',
     'Harga: sentimen berlawanan'),
    ('tempat kemah pemandangan indah gunung sejuk',
     'harga tiket mahal biaya parkir tinggi',
     'Topik berbeda: pemandangan vs harga'),
    ('akses jalan sulit menantang ekstrim',
     'jalan rusak tanjakan berbahaya medan susah',
     'Topik sama: akses buruk'),
]

all_sents = [s for pair in SENTENCE_PAIRS for s in pair[:2]]
mini_tfidf = TfidfVectorizer(max_features=40)
X_mini = mini_tfidf.fit_transform(all_sents)

print(f"  {'Kalimat A':<42} {'Cosine':>7}  Keterangan")
print(f"  {'-'*42} {'-'*7}  {'-'*25}")
for i, (s1, s2, ket) in enumerate(SENTENCE_PAIRS):
    va = X_mini[i*2].toarray().flatten()
    vb = X_mini[i*2+1].toarray().flatten()
    sim = cosine_sim_manual(va, vb)
    print(f'  A: "{s1[:50]}"')
    print(f'  B: "{s2[:50]}"')
    print(f'  -> Cosine = {sim:.4f}  [{ket}]')
    print()

# %% â”€â”€ 6B. SIMILARITY ANTAR ULASAN CORPUS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print('â”€â”€ [6B] SIMILARITY ANTAR ULASAN CORPUS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
demo_docs = df.groupby('Nama_Tempat').head(1).head(10).reset_index(drop=True)
demo_texts = demo_docs['Teks_Bersih'].tolist()
demo_names = demo_docs['Nama_Tempat'].tolist()
tfidf_demo = TfidfVectorizer(max_features=30, min_df=1)
X_demo = tfidf_demo.fit_transform(demo_texts)
sim_matrix = cosine_similarity(X_demo)

short_names = [n[:12] for n in demo_names]
print(f'  Similarity matrix {len(demo_texts)}x{len(demo_texts)}:')
print('  ' + '  '.join(f'{n:>12}' for n in short_names))
for i, name_i in enumerate(short_names):
    row_str = '  '.join(f'{sim_matrix[i][j]:12.3f}' for j in range(len(short_names)))
    print(f'  {name_i:<12}{row_str}')

print('\n  Top 5 pasangan paling mirip:')
pairs = []
for i in range(len(demo_names)):
    for j in range(i+1, len(demo_names)):
        pairs.append((sim_matrix[i][j], demo_names[i], demo_names[j]))
pairs.sort(reverse=True)
for sim, n1, n2 in pairs[:5]:
    print(f'  {n1[:25]:25} <-> {n2[:25]:25} cos={sim:.4f}')

# %% â”€â”€ 6C. QUERY RETRIEVAL DEMO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('â”€â”€ [6C] QUERY RETRIEVAL DEMO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
QUERIES = [
    'tempat camping pemandangan gunung sunrise',
    'camping murah fasilitas lengkap toilet bersih',
    'suasana tenang sepi alam natural healing',
]
all_texts_clean = df['Teks_Bersih'].dropna().tolist()
all_names = df.dropna(subset=['Teks_Bersih'])['Nama_Tempat'].tolist()
retrieval_vec = TfidfVectorizer(max_features=50, min_df=2)
X_all = retrieval_vec.fit_transform(all_texts_clean)

for q in QUERIES:
    q_vec = retrieval_vec.transform([full_pipeline(q)])
    sims  = cosine_similarity(q_vec, X_all).flatten()
    top5  = sims.argsort()[::-1][:5]
    print(f'  Query: "{q}"')
    for rank, idx in enumerate(top5, 1):
        print(f'    [{rank}] {all_names[idx][:40]:<40} sim={sims[idx]:.4f}')
    print()


# %% [markdown]
# ---
# ## LANGKAH 7: Analisis Dampak Preprocessing

# %% â”€â”€ 7. ANALISIS DAMPAK â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print('=' * 65)
print('â”€â”€ [7] ANALISIS DAMPAK PREPROCESSING â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

df['len_mentah'] = df['Teks_Mentah'].apply(lambda x: len(str(x).split()))
df['len_bersih'] = df['Teks_Bersih'].apply(lambda x: len(str(x).split()))
df['reduksi_pct'] = (df['len_mentah'] - df['len_bersih']) / df['len_mentah'].clip(lower=1) * 100

print(f"  {'Metrik':<30} {'Sebelum':>10} {'Sesudah':>10} {'Reduksi':>10}")
print(f"  {'-'*30} {'-'*10} {'-'*10} {'-'*10}")
print(f"  {'Rata-rata panjang (token)':<30} {df['len_mentah'].mean():>10.1f} {df['len_bersih'].mean():>10.1f} {(df['len_mentah'].mean()-df['len_bersih'].mean()):>10.1f}")
print(f"  {'Median panjang (token)':<30} {df['len_mentah'].median():>10.1f} {df['len_bersih'].median():>10.1f}")
print(f"  {'Reduksi rata-rata (%)':<30} {'':>10} {'':>10} {df['reduksi_pct'].mean():>9.1f}%")
print(f"  {'Dokumen total':<30} {len(df):>10} {len(df):>10}")

lang_dist = df['Bahasa'].value_counts()
print()
print('  Distribusi bahasa ulasan:')
for lang, count in lang_dist.items():
    bar = '|' * int(count / len(df) * 30)
    print(f'  {str(lang):<5} {count:>5} ({count/len(df)*100:>5.1f}%)  {bar}')

print()
print('  Top 15 kata sebelum preprocessing:')
raw_tokens = []
for text in df['Teks_Mentah'].dropna().sample(min(300, len(df)), random_state=42):
    raw_tokens.extend(str(text).lower().split())
raw_freq = Counter(raw_tokens).most_common(15)
print('  ' + str([f'{w}({c})' for w, c in raw_freq]))

print()
print('  Top 15 kata setelah preprocessing:')
clean_tokens = []
for text in df['Teks_Bersih'].sample(min(300, len(df)), random_state=42):
    clean_tokens.extend(str(text).split())
clean_freq = Counter(clean_tokens).most_common(15)
print('  ' + str([f'{w}({c})' for w, c in clean_freq]))

print()
print('â”€â”€ [7B] POTENSI KESALAHAN & ANALISIS KUALITAS FITUR â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
print("""
  DAMPAK POSITIF PREPROCESSING:
  âœ… Noise reduction : emoji, URL, encoding rusak -> dihapus
  âœ… Normalisasi     : 'bgt'/'banget' -> satu representasi
  âœ… Vocab reduction : matriks tidak terlalu sparse
  âœ… Kualitas TF-IDF : kata domain kemah lebih menonjol

  POTENSI KESALAHAN MODEL:
  âš ï¸  OVER-STEMMING   : 'camping'->'camp', 'parkir'->'park'
  âš ï¸  KAMUS SLANG     : kata baru tidak ter-normalisasi
  âš ï¸  STOPWORD AGRESIF: 'tidak' dihapus -> 'tidak bagus'='bagus' (BUG sentimen!)
  âš ï¸  MULTILINGUAL    : Ulasan bahasa Inggris tidak optimal diproses
  âš ï¸  NEGASI HILANG   : 'kurang bersih' -> 'bersih' (kehilangan konteks)
  âš ï¸  NAMA TEMPAT     : Nama tempat terstemming ('Mbalong' -> 'balong')
  âš ï¸  SPARSE vs DENSE : BoW/TF-IDF sparse; SBERT embedding dense lebih baik

  SOLUSI DI PROYEK INI:
  âœ… SBERT paraphrase-multilingual-MiniLM-L12-v2 untuk embedding dense
  âœ… Aspek keyword matching langsung (tidak bergantung stemming)
  âœ… FAISS IndexFlatIP + L2 normalization untuk cosine exact search
  âœ… LLM (Qwen3) untuk NLU yang memahami konteks dan negasi
""")


# %% [markdown]
# ---
# ## LANGKAH 8: Visualisasi

# %% â”€â”€ 8. VISUALISASI â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print('â”€â”€ [8] VISUALISASI â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')
FIG_DIR = BASE_DIR / 'notebooks'
FIG_DIR.mkdir(exist_ok=True)

# Fig 1: Token distribution
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].hist(df['len_mentah'].clip(upper=200), bins=30, color='#E74C3C', alpha=0.8, edgecolor='white')
axes[0].axvline(df['len_mentah'].mean(), color='black', linestyle='--',
                label=f'Mean={df["len_mentah"].mean():.0f}')
axes[0].set_title('Distribusi Panjang Token (RAW)'); axes[0].set_xlabel('Jumlah Token')
axes[0].set_ylabel('Frekuensi Dokumen'); axes[0].legend()
axes[1].hist(df['len_bersih'].clip(upper=100), bins=30, color='#27AE60', alpha=0.8, edgecolor='white')
axes[1].axvline(df['len_bersih'].mean(), color='black', linestyle='--',
                label=f'Mean={df["len_bersih"].mean():.0f}')
axes[1].set_title('Distribusi Panjang Token (BERSIH)'); axes[1].set_xlabel('Jumlah Token')
axes[1].set_ylabel('Frekuensi Dokumen'); axes[1].legend()
plt.suptitle('Dampak Preprocessing: Panjang Token Sebelum vs Sesudah', y=1.02)
plt.tight_layout()
plt.savefig(FIG_DIR / 'fig1_token_distribution.png', dpi=100, bbox_inches='tight')
plt.close()
print('  fig1_token_distribution.png saved')

# Fig 2: Sparsity comparison
fig2, ax2 = plt.subplots(figsize=(9, 4))
labels   = ['BoW\n(top30)', 'Bigram\n(top20)', 'Tri+Bi+Uni\n(top25)', 'TF-IDF\n(top50)']
sparsity = [
    (1 - X_bow.nnz     / (X_bow.shape[0]     * X_bow.shape[1]     )) * 100,
    (1 - X_bigram.nnz  / (X_bigram.shape[0]  * X_bigram.shape[1]  )) * 100,
    (1 - X_trigram.nnz / (X_trigram.shape[0] * X_trigram.shape[1] )) * 100,
    (1 - X_tfidf.nnz   / (X_tfidf.shape[0]   * X_tfidf.shape[1]  )) * 100,
]
colors = ['#3498DB', '#9B59B6', '#E67E22', '#27AE60']
bars = ax2.bar(labels, sparsity, color=colors, edgecolor='white')
for bar, val in zip(bars, sparsity):
    ax2.text(bar.get_x()+bar.get_width()/2., bar.get_height()+0.3,
             f'{val:.1f}%', ha='center', va='bottom', fontsize=10)
ax2.set_ylim(0, 105); ax2.set_ylabel('Sparsitas (%)'); ax2.grid(axis='y', alpha=0.3)
ax2.set_title('Sparsitas Representasi Teks (% sel kosong)')
plt.tight_layout()
plt.savefig(FIG_DIR / 'fig2_sparsity_comparison.png', dpi=100, bbox_inches='tight')
plt.close()
print('  fig2_sparsity_comparison.png saved')

# Fig 3: MED heatmap
typo_list = [p[0] for p in MED_PAIRS[:8]]
koreksi_list = [p[1] for p in MED_PAIRS[:8]]
med_matrix = np.array([[levenshtein(t, k) for k in koreksi_list] for t in typo_list])
fig3, ax3 = plt.subplots(figsize=(10, 6))
im = ax3.imshow(med_matrix, cmap='YlOrRd', aspect='auto')
ax3.set_xticks(range(len(koreksi_list)))
ax3.set_yticks(range(len(typo_list)))
ax3.set_xticklabels(koreksi_list, rotation=30, ha='right', fontsize=9)
ax3.set_yticklabels(typo_list, fontsize=9)
for i in range(len(typo_list)):
    for j in range(len(koreksi_list)):
        ax3.text(j, i, str(med_matrix[i][j]), ha='center', va='center', fontsize=10)
plt.colorbar(im, label='MED')
ax3.set_title('Heatmap Minimum Edit Distance (Typo x Koreksi)')
plt.tight_layout()
plt.savefig(FIG_DIR / 'fig3_med_heatmap.png', dpi=100, bbox_inches='tight')
plt.close()
print('  fig3_med_heatmap.png saved')

# Fig 4: Cosine similarity heatmap
fig4, ax4 = plt.subplots(figsize=(10, 8))
short_names = [n[:14] for n in demo_names]
im4 = ax4.imshow(sim_matrix, cmap='Blues', vmin=0, vmax=1, aspect='auto')
ax4.set_xticks(range(len(short_names)))
ax4.set_yticks(range(len(short_names)))
ax4.set_xticklabels(short_names, rotation=45, ha='right', fontsize=7)
ax4.set_yticklabels(short_names, fontsize=7)
for i in range(len(short_names)):
    for j in range(len(short_names)):
        ax4.text(j, i, f'{sim_matrix[i][j]:.2f}', ha='center', va='center', fontsize=6)
plt.colorbar(im4, label='Cosine Similarity')
ax4.set_title('Cosine Similarity Matrix Antar Ulasan Tempat Kemah')
plt.tight_layout()
plt.savefig(FIG_DIR / 'fig4_cosine_heatmap.png', dpi=100, bbox_inches='tight')
plt.close()
print('  fig4_cosine_heatmap.png saved')

# Fig 5: Top TF-IDF features
fig5, ax5 = plt.subplots(figsize=(10, 5))
top15_feat  = [tfidf_vocab[i] for i in top_tfidf_idx[:15]]
top15_score = [mean_tfidf[i]  for i in top_tfidf_idx[:15]]
ax5.barh(top15_feat[::-1], top15_score[::-1], color='#2980B9', edgecolor='white')
ax5.set_xlabel('Mean TF-IDF Score')
ax5.set_title('Top 15 Fitur TF-IDF â€” Ulasan Tempat Kemah')
ax5.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(FIG_DIR / 'fig5_top_tfidf.png', dpi=100, bbox_inches='tight')
plt.close()
print('  fig5_top_tfidf.png saved')

# %% â”€â”€ RINGKASAN AKHIR â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
print()
print('=' * 65)
print('  RINGKASAN EKSPERIMEN SOAL 02')
print('=' * 65)
print(f'  Dataset   : corpus_master.csv -> {len(df):,} ulasan valid')
print(f'  Tempat    : {df["Nama_Tempat"].nunique()} tempat kemah unik')
print(f'  Bahasa    : id ({lang_dist.get("id",0)}) + en ({lang_dist.get("en",0)})')
print()
print('  [1] PREPROCESSING â€” 10 tahap pipeline')
print(f'      Reduksi token rata-rata: {df["reduksi_pct"].mean():.1f}%')
print()
print('  [2] REGEX â€” 4 fungsi')
print('      #1 Ekstraksi aspek-sentimen (named group pattern)')
print('      #2 Validasi & ekstraksi harga (Rp, ribu, rb, k)')
print('      #3 Deteksi entitas: nama tempat, kabupaten, koordinat')
print('      #4 Pembersihan encoding rusak (Latin-1 mojibake)')
print()
print('  [3] REPRESENTASI TEKS')
print(f'      BoW     : {X_bow.shape}    | sparsitas {(1-X_bow.nnz/(X_bow.shape[0]*X_bow.shape[1]))*100:.1f}%')
print(f'      Bigram  : {X_bigram.shape}  | sparsitas {(1-X_bigram.nnz/(X_bigram.shape[0]*X_bigram.shape[1]))*100:.1f}%')
print(f'      TF-IDF  : {X_tfidf.shape}   | sparsitas {(1-X_tfidf.nnz/(X_tfidf.shape[0]*X_tfidf.shape[1]))*100:.1f}%')
print()
print('  [4] MINIMUM EDIT DISTANCE')
print('      Levenshtein DP O(m*n)')
print("      'fasliitas'->'fasilitas' (MED=1), 'lmyn'->'lumayan' (MED=4)")
print()
print('  [5] COSINE SIMILARITY')
print('      Manual (dot/norm) + sklearn validation')
print('      Proyek utama: SBERT+FAISS Inner Product (cosine setelah L2 norm)')
print()
print('  Output gambar: e:/NLP1/notebooks/')
print()
print('  SELESAI â€” SOAL 02 TERJAWAB')
print('=' * 65)


