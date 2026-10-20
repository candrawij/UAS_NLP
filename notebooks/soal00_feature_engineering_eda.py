# ============================================================
# SOAL 00: Feature Engineering & Exploratory Data Analysis (EDA)
# ============================================================
# Project  : UAS NLP -- Kemah Finder
# Tujuan   : Memperkaya corpus_master.csv dengan variabel
#            kuantitatif baru tanpa scraping ulang, lalu
#            menghasilkan visualisasi EDA lengkap.
# Output   : data/processed/corpus_eda.csv
# ============================================================

# %% [markdown]
# # Feature Engineering & EDA -- Kemah Finder
# ## Dari Dataset Mentah ke Dataset Kaya Fitur Kuantitatif

# %% -- IMPORT ----------------------------------------------------------------
import re
import json
import warnings
import numpy as np
import pandas as pd
from pathlib import Path
from collections import Counter

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings('ignore')

BASE_DIR    = Path(__file__).resolve().parent.parent
CORPUS_PATH = BASE_DIR / 'data' / 'raw' / 'corpus_master.csv'
OUTPUT_CSV  = BASE_DIR / 'data' / 'processed' / 'corpus_eda.csv'
FIG_DIR     = BASE_DIR / 'reports'
FIG_DIR.mkdir(exist_ok=True)

print('=' * 70)
print('  FEATURE ENGINEERING & EDA -- Kemah Finder')
print('  Input  :', CORPUS_PATH.name)
print('  Output :', OUTPUT_CSV.name)
print('=' * 70)


# ============================================================
# BAGIAN 1 -- LOAD DATA MENTAH
# ============================================================
print('\n-- [1] LOAD DATA MENTAH ------------------------------------------------')
df = pd.read_csv(CORPUS_PATH, encoding='utf-8')
print(f'  Baris   : {len(df):,}')
print(f'  Kolom   : {df.shape[1]}')
print(f'  Tempat  : {df["nama_tempat"].nunique()}')
print()

cols_check = [
    'rating_total_tempat', 'rating_ulasan', 'teks_mentah',
    'tanggal_publikasi', 'scraped_at', 'foto_ulasan',
    'is_local_guide', 'reviewer_total_reviews', 'likes_count',
    'latitude', 'longitude', 'bahasa',
]
print('  Status missing values pada kolom kunci:')
for col in cols_check:
    if col in df.columns:
        n_null = df[col].isna().sum()
        pct    = n_null / len(df) * 100
        status = 'OK' if n_null == 0 else f'WARN {n_null} null ({pct:.1f}%)'
        print(f'    {col:35} {status}')


# ============================================================
# BAGIAN 2 -- DATA CLEANING
# ============================================================
print('\n-- [2] DATA CLEANING ---------------------------------------------------')

# -- 2A. Cleaning: rating_total_tempat (koma vs titik desimal) ----------------
# MASALAH : Ada nilai "4,6" dan "4.6" di satu kolom
# AKIBAT  : Pandas membaca kolom sebagai object/string, bukan float
# SOLUSI  : Ganti koma -> titik, konversi ke float

print('\n  [2A] Membersihkan rating_total_tempat ...')
print('  Nilai unik SEBELUM:', sorted(df['rating_total_tempat'].astype(str).unique()))

df['rating_total_tempat_clean'] = (
    df['rating_total_tempat']
    .astype(str)
    .str.strip()
    .str.replace(',', '.', regex=False)   # "4,6" -> "4.6"
    .pipe(pd.to_numeric, errors='coerce') # konversi ke float
)

print('  Nilai unik SESUDAH:', sorted(df['rating_total_tempat_clean'].unique()))
print(f'  Null sesudah konversi: {df["rating_total_tempat_clean"].isna().sum()}')

# -- 2B. Imputasi reviewer_total_reviews (null -> median) ---------------------
print('\n  [2B] Imputasi reviewer_total_reviews ...')
median_reviews = df['reviewer_total_reviews'].median()
df['reviewer_total_reviews_clean'] = df['reviewer_total_reviews'].fillna(median_reviews)
print(f'  Null sebelum : {df["reviewer_total_reviews"].isna().sum()}')
print(f'  Null sesudah : {df["reviewer_total_reviews_clean"].isna().sum()}')
print(f'  Median       : {median_reviews:.0f}')

# -- 2C. Parse kolom datetime --------------------------------------------------
print('\n  [2C] Parse kolom datetime ...')
df['tanggal_publikasi_dt'] = pd.to_datetime(df['tanggal_publikasi'], errors='coerce', utc=True)
df['scraped_at_dt']        = pd.to_datetime(df['scraped_at'],        errors='coerce', utc=True)
null_tgl = df['tanggal_publikasi_dt'].isna().sum()
print(f'  tanggal_publikasi: parse selesai ({null_tgl} baris gagal)')


# ============================================================
# BAGIAN 3 -- FEATURE ENGINEERING: 16 FITUR BARU
# ============================================================
print('\n-- [3] FEATURE ENGINEERING --------------------------------------------')

# -- 3A. FITUR TEKS: panjang ulasan ------------------------------------------
# Dibuat dari teks_mentah yang sudah ada, tanpa perlu scraping ulang
print('\n  [3A] Fitur panjang teks ...')
df['review_char_count'] = df['teks_mentah'].fillna('').apply(len)
df['review_word_count'] = df['teks_mentah'].fillna('').apply(lambda x: len(str(x).split()))

def categorize_length(n):
    if n <= 5:   return 'sangat_pendek'
    if n <= 20:  return 'pendek'
    if n <= 50:  return 'sedang'
    if n <= 100: return 'panjang'
    return 'sangat_panjang'

df['review_length_cat'] = df['review_word_count'].apply(categorize_length)

print(f'  review_char_count : min={df["review_char_count"].min()}, '
      f'median={df["review_char_count"].median():.0f}, '
      f'max={df["review_char_count"].max()}')
print(f'  review_word_count : min={df["review_word_count"].min()}, '
      f'median={df["review_word_count"].median():.0f}, '
      f'max={df["review_word_count"].max()}')
print('  review_length_cat :', df['review_length_cat'].value_counts().to_dict())

# -- 3B. FITUR WAKTU: umur ulasan ---------------------------------------------
# Selisih hari antara tanggal_publikasi dan scraped_at
# Berguna untuk mendeteksi apakah ada pola rating pada ulasan lama vs baru
print('\n  [3B] Fitur waktu ...')
df['review_age_days'] = (
    df['scraped_at_dt'] - df['tanggal_publikasi_dt']
).dt.total_seconds() / 86400

df['publish_month'] = df['tanggal_publikasi_dt'].dt.month
df['publish_year']  = df['tanggal_publikasi_dt'].dt.year
df['publish_dow']   = df['tanggal_publikasi_dt'].dt.day_name()

null_age = df['review_age_days'].isna().sum()
print(f'  review_age_days : min={df["review_age_days"].min():.1f} hari, '
      f'median={df["review_age_days"].median():.1f} hari, '
      f'max={df["review_age_days"].max():.1f} hari')
print(f'  Null: {null_age}')

# -- 3C. FITUR RATING: deviasi reviewer dari konsensus -----------------------
# rating_difference = rating individu - rata-rata tempat
# Nilai negatif -> reviewer jauh lebih kritis dari rata-rata
# Nilai positif -> reviewer jauh lebih puas dari rata-rata
print('\n  [3C] Fitur rating_difference ...')
df['rating_difference'] = (df['rating_ulasan'] - df['rating_total_tempat_clean']).round(2)

# Outlier flag: reviewer yang sangat berbeda dari konsensus (|selisih| > 1.5)
df['is_rating_outlier'] = (df['rating_difference'].abs() > 1.5).astype(int)

n_out = df['is_rating_outlier'].sum()
print(f'  rating_difference : min={df["rating_difference"].min():.2f}, '
      f'mean={df["rating_difference"].mean():.2f}, '
      f'max={df["rating_difference"].max():.2f}')
print(f'  is_rating_outlier : {n_out} ({n_out/len(df)*100:.1f}%) -- reviewer jauh dari konsensus')

# -- 3D. FITUR REVIEWER: kredibilitas reviewer --------------------------------
print('\n  [3D] Fitur reviewer ...')
df['is_local_guide_int']   = df['is_local_guide'].astype(int)
df['reviewer_log_reviews'] = np.log1p(df['reviewer_total_reviews_clean'])

def categorize_reviewer(n):
    if n <= 5:   return 'pemula'          # 1-5 ulasan
    if n <= 25:  return 'reguler'         # 6-25 ulasan
    if n <= 100: return 'aktif'           # 26-100 ulasan
    return 'power_reviewer'               # > 100 ulasan

df['reviewer_tier'] = df['reviewer_total_reviews_clean'].apply(categorize_reviewer)
print('  reviewer_tier:', df['reviewer_tier'].value_counts().to_dict())

# -- 3E. FITUR FOTO PROFIL REVIEWER ------------------------------------------
# CATATAN TEKNIS: kolom foto_ulasan berisi URL avatar reviewer (w36-h36),
# BUKAN foto yang diunggah reviewer ke ulasan mereka. Scraper hanya menyimpan
# thumbnail profil Google. Oleh karena itu kita buat:
#   has_reviewer_avatar = 1 jika reviewer punya foto profil (list tidak kosong)
print('\n  [3E] Fitur has_reviewer_avatar ...')

def parse_foto_count(val):
    try:
        urls = json.loads(str(val))
        return len(urls) if isinstance(urls, list) else 0
    except Exception:
        return 0

df['has_reviewer_avatar'] = df['foto_ulasan'].apply(
    lambda x: 1 if parse_foto_count(x) > 0 else 0
)
print(f'  Reviewer dengan avatar: {df["has_reviewer_avatar"].sum():,} '
      f'({df["has_reviewer_avatar"].mean()*100:.1f}%)')

# -- 3F. FITUR BAHASA ---------------------------------------------------------
print('\n  [3F] Fitur bahasa ...')
df['is_indonesian'] = (df['bahasa'] == 'id').astype(int)
print('  Distribusi bahasa:', df['bahasa'].value_counts().to_dict())

# -- 3G. FITUR SPASIAL (dari koordinat GPS) -----------------------------------
# Jarak Euclidean ke pusat geografis rata-rata semua tempat kemah
# (Perkiraan relatif, bukan geodetik Haversine -- cukup untuk EDA)
print('\n  [3G] Fitur spasial dari koordinat ...')
center_lat = df['latitude'].mean()
center_lon = df['longitude'].mean()
df['dist_to_center_deg'] = np.sqrt(
    (df['latitude']  - center_lat) ** 2 +
    (df['longitude'] - center_lon) ** 2
).round(4)
print(f'  Pusat geografis : ({center_lat:.4f}, {center_lon:.4f})')
print(f'  dist_to_center_deg : '
      f'min={df["dist_to_center_deg"].min():.4f}, '
      f'max={df["dist_to_center_deg"].max():.4f}')


# ============================================================
# BAGIAN 4 -- REKAPITULASI FITUR
# ============================================================
print('\n-- [4] REKAPITULASI FITUR ---------------------------------------------')

FITUR_BARU = {
    # Teks
    'review_char_count'        : ('numerik_kontinu',   'Jumlah karakter teks ulasan'),
    'review_word_count'        : ('numerik_kontinu',   'Jumlah kata teks ulasan'),
    'review_length_cat'        : ('kategorik_ordinal', 'Kategori panjang ulasan (5 level)'),
    # Waktu
    'review_age_days'          : ('numerik_kontinu',   'Umur ulasan saat scraping (hari)'),
    'publish_month'            : ('numerik_diskrit',   'Bulan publikasi ulasan'),
    'publish_year'             : ('numerik_diskrit',   'Tahun publikasi ulasan'),
    'publish_dow'              : ('kategorik_nominal', 'Hari dalam seminggu saat publikasi'),
    # Rating
    'rating_total_tempat_clean': ('numerik_kontinu',   'Rating rata-rata tempat (sudah dibersihkan)'),
    'rating_difference'        : ('numerik_kontinu',   'Selisih rating reviewer vs. rata-rata tempat'),
    'is_rating_outlier'        : ('biner',             'Flag: reviewer sangat berbeda dari konsensus'),
    # Reviewer
    'is_local_guide_int'       : ('biner',             'Flag: reviewer adalah Local Guide Google'),
    'reviewer_log_reviews'     : ('numerik_kontinu',   'Log1p(reviewer_total_reviews) -- setelah skew correction'),
    'reviewer_tier'            : ('kategorik_ordinal', 'Tier reviewer: pemula/reguler/aktif/power'),
    'has_reviewer_avatar'      : ('biner',             'Flag: reviewer punya foto profil'),
    # Bahasa
    'is_indonesian'            : ('biner',             'Flag: ulasan berbahasa Indonesia'),
    # Spasial
    'dist_to_center_deg'       : ('numerik_kontinu',   'Jarak Euclidean ke pusat geografis dataset'),
}

print(f'\n  Total fitur baru: {len(FITUR_BARU)}')
print()
header = f"  {'Nama Fitur':<35} {'Tipe':<22} Deskripsi"
print(header)
print('  ' + '-' * 100)
for feat, (tipe, desc) in FITUR_BARU.items():
    print(f'  {feat:<35} {tipe:<22} {desc}')

print(f'\n  Komposisi tipe fitur baru:')
tipe_counts = Counter(v[0] for v in FITUR_BARU.values())
for tipe, cnt in sorted(tipe_counts.items()):
    print(f'    {tipe:<25} : {cnt}')


# ============================================================
# BAGIAN 5 -- VISUALISASI EDA (7 grafik)
# ============================================================
print('\n-- [5] VISUALISASI EDA ------------------------------------------------')

P_BLUE   = '#4361EE'
P_PINK   = '#F72585'
P_GREEN  = '#2DC653'
P_ORANGE = '#FFA500'
RATING_COLORS = {1: '#D62828', 2: '#F77F00', 3: '#FCBF49', 4: '#90E0EF', 5: '#2DC653'}

# -- 5A. Distribusi Rating & Rating Difference --------------------------------
print('  [5A] Rating analysis...')
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
fig.suptitle('Distribusi & Analisis Rating Ulasan', fontsize=14, fontweight='bold')

rc = df['rating_ulasan'].value_counts().sort_index()
bars = axes[0].bar(rc.index, rc.values,
                   color=[RATING_COLORS[i] for i in rc.index],
                   edgecolor='white', linewidth=0.8)
for bar, val in zip(bars, rc.values):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 15,
                 f'{val:,}', ha='center', fontsize=10, fontweight='bold')
axes[0].set_title('Distribusi Rating Ulasan (1-5 bintang)')
axes[0].set_xlabel('Rating')
axes[0].set_ylabel('Jumlah Ulasan')
axes[0].set_xticks([1,2,3,4,5])

axes[1].hist(df['rating_difference'].dropna(), bins=30,
             color=P_BLUE, edgecolor='white', alpha=0.85)
axes[1].axvline(0, color=P_PINK, linestyle='--', lw=1.5, label='Titik netral (0)')
axes[1].axvline(df['rating_difference'].mean(), color=P_ORANGE, linestyle='--',
                lw=1.5, label=f'Mean ({df["rating_difference"].mean():.2f})')
axes[1].set_title('Distribusi rating_difference\n(rating reviewer - rating rata-rata tempat)')
axes[1].set_xlabel('Selisih Rating')
axes[1].set_ylabel('Frekuensi')
axes[1].legend(fontsize=9)

df_box = df.copy()
df_box['nm_pendek'] = df_box['nama_tempat'].str[:16]
order = df_box.groupby('nm_pendek')['rating_difference'].median().sort_values().index
axes[2].boxplot(
    [df_box[df_box['nm_pendek'] == nm]['rating_difference'].dropna() for nm in order],
    labels=order, patch_artist=True,
    boxprops=dict(facecolor='#4361EE22', color=P_BLUE),
    medianprops=dict(color=P_PINK, linewidth=2),
    whiskerprops=dict(color=P_BLUE),
    capprops=dict(color=P_BLUE),
)
axes[2].axhline(0, color='grey', linestyle='--', lw=1)
axes[2].set_title('Rating Difference per Tempat')
axes[2].set_xlabel('Tempat Kemah')
axes[2].set_ylabel('Selisih Rating')
axes[2].tick_params(axis='x', rotation=45)

plt.tight_layout()
fig.savefig(FIG_DIR / 'eda01_rating_analysis.png', dpi=150, bbox_inches='tight')
plt.close()
print('    Disimpan: eda01_rating_analysis.png')

# -- 5B. Distribusi Panjang Ulasan -------------------------------------------
print('  [5B] Review length...')
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
fig.suptitle('Analisis Panjang Teks Ulasan', fontsize=14, fontweight='bold')

axes[0].hist(df['review_word_count'], bins=50, color=P_BLUE, edgecolor='white', alpha=0.85)
axes[0].axvline(df['review_word_count'].median(), color=P_PINK, linestyle='--', lw=1.5,
                label=f'Median ({df["review_word_count"].median():.0f} kata)')
axes[0].set_title('Distribusi Jumlah Kata (review_word_count)')
axes[0].set_xlabel('Jumlah Kata')
axes[0].set_ylabel('Frekuensi')
axes[0].legend()

axes[1].scatter(df['review_word_count'], df['review_char_count'],
                alpha=0.25, s=10, color=P_BLUE)
m, b = np.polyfit(df['review_word_count'], df['review_char_count'], 1)
x_range = np.linspace(0, df['review_word_count'].max(), 100)
axes[1].plot(x_range, m * x_range + b, color=P_PINK, lw=1.5,
             label=f'y = {m:.1f}x + {b:.0f}')
axes[1].set_title('Word Count vs. Char Count\n(linier -> sangat berkorelasi)')
axes[1].set_xlabel('Jumlah Kata')
axes[1].set_ylabel('Jumlah Karakter')
axes[1].legend()

length_counts = df['review_length_cat'].value_counts()
cat_order  = ['sangat_pendek', 'pendek', 'sedang', 'panjang', 'sangat_panjang']
cat_order  = [c for c in cat_order if c in length_counts.index]
sizes      = [length_counts.get(c, 0) for c in cat_order]
cat_colors = ['#E9C46A', '#F4A261', '#E76F51', '#264653', '#2A9D8F']
wedges, texts, autotexts = axes[2].pie(
    sizes, labels=cat_order, autopct='%1.1f%%',
    colors=cat_colors[:len(cat_order)], startangle=90,
    pctdistance=0.82, wedgeprops=dict(width=0.55)
)
axes[2].set_title('Kategori Panjang Ulasan (Donut)')

plt.tight_layout()
fig.savefig(FIG_DIR / 'eda02_review_length.png', dpi=150, bbox_inches='tight')
plt.close()
print('    Disimpan: eda02_review_length.png')

# -- 5C. Profil Reviewer -------------------------------------------------------
print('  [5C] Reviewer profile...')
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
fig.suptitle('Profil Reviewer', fontsize=14, fontweight='bold')

tier_order  = ['pemula', 'reguler', 'aktif', 'power_reviewer']
tier_counts = df['reviewer_tier'].value_counts()
tier_vals   = [tier_counts.get(t, 0) for t in tier_order]
tier_colors = ['#ADB5BD', '#4CC9F0', '#4361EE', '#7209B7']
bars = axes[0].barh(tier_order, tier_vals, color=tier_colors, edgecolor='white')
for bar, val in zip(bars, tier_vals):
    axes[0].text(bar.get_width() + 8, bar.get_y() + bar.get_height()/2,
                 f'{val:,}', va='center', fontsize=10)
axes[0].set_title('Distribusi Tier Reviewer')
axes[0].set_xlabel('Jumlah Ulasan')
axes[0].set_xlim(0, max(tier_vals) * 1.15)

axes[1].hist(df['reviewer_log_reviews'], bins=30, color='#4CC9F0', edgecolor='white', alpha=0.85)
axes[1].set_title('Log(reviewer_total_reviews)\nDistribusi setelah log-transform')
axes[1].set_xlabel('log1p(total reviews)')
axes[1].set_ylabel('Frekuensi')

lg_true  = df[df['is_local_guide']]['rating_ulasan']
lg_false = df[~df['is_local_guide']]['rating_ulasan']
vp = axes[2].violinplot([lg_false, lg_true], positions=[0, 1],
                         showmedians=True, showextrema=True)
for pc, color in zip(vp['bodies'], ['#ADB5BD', '#4361EE']):
    pc.set_facecolor(color)
    pc.set_alpha(0.7)
vp['cmedians'].set_color(P_PINK)
axes[2].set_xticks([0, 1])
axes[2].set_xticklabels(['Regular Reviewer', 'Local Guide'])
axes[2].set_ylabel('Rating yang Diberikan')
axes[2].set_title('Rating: Local Guide vs. Regular\n(Violin Plot)')

plt.tight_layout()
fig.savefig(FIG_DIR / 'eda03_reviewer_profile.png', dpi=150, bbox_inches='tight')
plt.close()
print('    Disimpan: eda03_reviewer_profile.png')

# -- 5D. Heatmap Korelasi Fitur Numerik ---------------------------------------
print('  [5D] Correlation heatmap...')
NUMERIC_COLS = [
    'rating_ulasan', 'rating_total_tempat_clean', 'rating_difference',
    'review_word_count', 'review_char_count', 'review_age_days',
    'likes_count', 'reviewer_log_reviews', 'is_local_guide_int',
    'has_reviewer_avatar', 'is_indonesian', 'is_rating_outlier',
    'dist_to_center_deg',
]
NUMERIC_COLS = [c for c in NUMERIC_COLS if c in df.columns]
corr_matrix  = df[NUMERIC_COLS].corr()

label_map = {
    'rating_ulasan'             : 'rating_reviewer',
    'rating_total_tempat_clean' : 'rating_tempat',
    'rating_difference'         : 'rating_diff',
    'review_word_count'         : 'word_count',
    'review_char_count'         : 'char_count',
    'review_age_days'           : 'umur_hari',
    'likes_count'               : 'likes',
    'reviewer_log_reviews'      : 'log_reviews',
    'is_local_guide_int'        : 'local_guide',
    'has_reviewer_avatar'       : 'has_avatar',
    'is_indonesian'             : 'bahasa_id',
    'is_rating_outlier'         : 'rating_outlier',
    'dist_to_center_deg'        : 'dist_center',
}
corr_matrix.index   = [label_map.get(c, c) for c in corr_matrix.index]
corr_matrix.columns = [label_map.get(c, c) for c in corr_matrix.columns]

fig, ax = plt.subplots(figsize=(12, 10))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(
    corr_matrix, mask=mask, annot=True, fmt='.2f',
    cmap='RdBu_r', center=0, vmin=-1, vmax=1,
    linewidths=0.5, linecolor='white',
    cbar_kws={'shrink': 0.8, 'label': 'Koefisien Korelasi Pearson'},
    ax=ax
)
ax.set_title('Heatmap Korelasi Antar Fitur Numerik (Kemah Finder EDA)',
             fontsize=14, fontweight='bold', pad=15)
ax.tick_params(axis='x', rotation=45)
ax.tick_params(axis='y', rotation=0)
plt.tight_layout()
fig.savefig(FIG_DIR / 'eda04_correlation_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print('    Disimpan: eda04_correlation_heatmap.png')

# -- 5E. Analisis Temporal -----------------------------------------------------
print('  [5E] Temporal analysis...')
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
fig.suptitle('Analisis Temporal Ulasan', fontsize=14, fontweight='bold')

ages_valid = df['review_age_days'].dropna()
axes[0].hist(ages_valid, bins=40, color='#4CC9F0', edgecolor='white', alpha=0.85)
axes[0].axvline(ages_valid.median(), color=P_PINK, linestyle='--',
                label=f'Median ({ages_valid.median():.0f} hari)')
axes[0].set_title('Distribusi Umur Ulasan\n(hari dari publikasi ke scraping)')
axes[0].set_xlabel('Umur Ulasan (hari)')
axes[0].set_ylabel('Frekuensi')
axes[0].legend()

_age_filled = df['review_age_days'].fillna(df['review_age_days'].median())
_age_codes, _bins = pd.qcut(_age_filled, q=4, retbins=True, duplicates='drop')
n_bins = len(_bins) - 1
_label_pool = ['Q1 (baru)', 'Q2', 'Q3', 'Q4 (lama)']
_labels = _label_pool[:n_bins]
df['age_quartile'] = pd.cut(_age_filled, bins=_bins, labels=_labels, include_lowest=True)
valid_qtiles = [q for q in _labels if q in df['age_quartile'].cat.categories]
groups = [df[df['age_quartile'] == q]['review_word_count'] for q in valid_qtiles]
axes[1].boxplot(
    groups, labels=[q.replace(' ', '\n') for q in valid_qtiles],
    patch_artist=True,
    boxprops=dict(facecolor='#4361EE22', color=P_BLUE),
    medianprops=dict(color=P_PINK, linewidth=2)
)
axes[1].set_title('Panjang Ulasan vs. Kuartil Umur')
axes[1].set_xlabel('Kuartil Umur Ulasan')
axes[1].set_ylabel('Jumlah Kata')

if df['publish_dow'].notna().any():
    dow_order  = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    dow_counts = df['publish_dow'].value_counts().reindex(dow_order).fillna(0)
    dow_labels = ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min']
    bar_colors = [P_PINK if d in ['Saturday','Sunday'] else P_BLUE for d in dow_order]
    axes[2].bar(dow_labels, dow_counts.values, color=bar_colors, edgecolor='white')
    axes[2].set_title('Distribusi Hari Publikasi Ulasan\n(merah = weekend)')
    axes[2].set_xlabel('Hari')
    axes[2].set_ylabel('Jumlah Ulasan')

plt.tight_layout()
fig.savefig(FIG_DIR / 'eda05_temporal_analysis.png', dpi=150, bbox_inches='tight')
plt.close()
print('    Disimpan: eda05_temporal_analysis.png')

# -- 5F. Scatter Matrix Fitur Kunci -------------------------------------------
print('  [5F] Scatter matrix...')
PAIR_COLS = ['rating_ulasan', 'review_word_count', 'rating_difference',
             'reviewer_log_reviews', 'review_age_days']
PAIR_COLS = [c for c in PAIR_COLS if c in df.columns]
df_pair = df[PAIR_COLS + ['is_local_guide']].dropna().copy()
df_pair['Reviewer'] = df_pair['is_local_guide'].map({True: 'Local Guide', False: 'Regular'})

n = len(PAIR_COLS)
fig = plt.figure(figsize=(14, 14))
for i, col_y in enumerate(PAIR_COLS):
    for j, col_x in enumerate(PAIR_COLS):
        ax = fig.add_subplot(n, n, i * n + j + 1)
        if i == j:
            ax.hist(df_pair[df_pair['Reviewer'] == 'Local Guide'][col_x],
                    bins=20, alpha=0.6, color='#4361EE', label='Local Guide')
            ax.hist(df_pair[df_pair['Reviewer'] == 'Regular'][col_x],
                    bins=20, alpha=0.6, color='#F72585', label='Regular')
            if i == 0:
                ax.legend(fontsize=7)
        else:
            for reviewer, color in [('Local Guide', '#4361EE'), ('Regular', '#F72585')]:
                subset = df_pair[df_pair['Reviewer'] == reviewer]
                ax.scatter(subset[col_x], subset[col_y], alpha=0.2, s=5, color=color)
        if i == n - 1:
            ax.set_xlabel(col_x.replace('_', '\n'), fontsize=8)
        if j == 0:
            ax.set_ylabel(col_y.replace('_', '\n'), fontsize=8)
        ax.tick_params(labelsize=7)

fig.suptitle('Scatter Matrix -- Fitur Numerik Kunci (Biru: Local Guide | Merah: Regular)',
             fontsize=13, fontweight='bold', y=1.01)
plt.tight_layout()
fig.savefig(FIG_DIR / 'eda06_scatter_matrix.png', dpi=150, bbox_inches='tight')
plt.close()
print('    Disimpan: eda06_scatter_matrix.png')

# -- 5G. Heatmap Cross-tab Rating x Tempat x Tier ----------------------------
print('  [5G] Cross-tab heatmap...')
pivot = df.pivot_table(
    values='rating_ulasan', index='reviewer_tier',
    columns='nama_tempat', aggfunc='mean'
)
pivot.columns = [c[:16] for c in pivot.columns]

fig, ax = plt.subplots(figsize=(14, 5))
sns.heatmap(pivot, annot=True, fmt='.2f', cmap='YlGnBu',
            linewidths=0.5, linecolor='white',
            cbar_kws={'label': 'Rata-rata Rating'},
            ax=ax)
ax.set_title('Rata-rata Rating per Tier Reviewer x Tempat Kemah',
             fontsize=13, fontweight='bold')
ax.set_xlabel('Tempat Kemah')
ax.set_ylabel('Tier Reviewer')
ax.tick_params(axis='x', rotation=45)
plt.tight_layout()
fig.savefig(FIG_DIR / 'eda07_rating_crosstab_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print('    Disimpan: eda07_rating_crosstab_heatmap.png')


# ============================================================
# BAGIAN 6 -- SIMPAN DATASET EDA
# ============================================================
print('\n-- [6] MENYIMPAN DATASET EDA ------------------------------------------')

COLS_FINAL = [
    # Identitas
    'place_id', 'nama_tempat', 'kabupaten',
    'latitude', 'longitude', 'dist_to_center_deg',
    # Teks
    'teks_mentah', 'bahasa', 'is_indonesian',
    'review_char_count', 'review_word_count', 'review_length_cat',
    # Waktu
    'tanggal_publikasi', 'scraped_at',
    'review_age_days', 'publish_year', 'publish_month', 'publish_dow',
    # Rating
    'rating_ulasan', 'rating_total_tempat_clean',
    'rating_difference', 'is_rating_outlier',
    # Reviewer
    'is_local_guide', 'is_local_guide_int',
    'reviewer_total_reviews_clean', 'reviewer_log_reviews', 'reviewer_tier',
    'has_reviewer_avatar', 'likes_count',
]
COLS_FINAL = [c for c in COLS_FINAL if c in df.columns]
df_eda = df[COLS_FINAL].copy()
df_eda.to_csv(OUTPUT_CSV, index=False, encoding='utf-8')
print(f'  Disimpan : {OUTPUT_CSV}')
print(f'  Shape    : {df_eda.shape}')
print(f'  Kolom    : {df_eda.columns.tolist()}')


# ============================================================
# BAGIAN 7 -- RINGKASAN AKHIR
# ============================================================
print('\n' + '=' * 70)
print('  RINGKASAN FEATURE ENGINEERING & EDA')
print('=' * 70)
print(f'\n  Input  : corpus_master.csv  ({len(df):,} baris, 29 kolom asli)')
print(f'  Output : corpus_eda.csv     ({len(df_eda):,} baris, {len(df_eda.columns)} kolom)')
print(f'\n  Fitur baru ({len(FITUR_BARU)}) -- breakdown tipe:')
for tipe, cnt in sorted(Counter(v[0] for v in FITUR_BARU.values()).items()):
    print(f'    {tipe:<25} : {cnt}')

print(f'\n  Visualisasi tersimpan di: {FIG_DIR}')
for viz in [
    'eda01_rating_analysis.png       -- Distribusi rating & rating_difference',
    'eda02_review_length.png         -- Distribusi panjang ulasan',
    'eda03_reviewer_profile.png      -- Profil reviewer & tier',
    'eda04_correlation_heatmap.png   -- Heatmap korelasi fitur numerik',
    'eda05_temporal_analysis.png     -- Analisis temporal & umur ulasan',
    'eda06_scatter_matrix.png        -- Scatter matrix fitur kunci',
    'eda07_rating_crosstab_heatmap.png -- Cross-tab rating x tempat x tier',
]:
    print(f'    {viz}')

print()
lg_mean  = df[df['is_local_guide']]['rating_ulasan'].mean()
reg_mean = df[~df['is_local_guide']]['rating_ulasan'].mean()
r_wc_cc  = df['review_word_count'].corr(df['review_char_count'])
print('  Temuan EDA Utama:')
print(f'    - {df["is_rating_outlier"].mean()*100:.1f}% reviewer memberikan rating sangat berbeda dari konsensus tempat')
print(f'    - Local Guide rata-rata beri rating {lg_mean:.2f} vs. regular reviewer {reg_mean:.2f}')
print(f'    - word_count & char_count sangat berkorelasi (r = {r_wc_cc:.2f}) -- redundan, pilih salah satu')
print(f'    - {df["is_indonesian"].mean()*100:.1f}% ulasan berbahasa Indonesia')
print(f'    - reviewer_total_reviews sangat skewed (median={df["reviewer_total_reviews_clean"].median():.0f}, max={df["reviewer_total_reviews_clean"].max():.0f})')
print(f'    - Log-transform efektif: reviewer_log_reviews mendekati distribusi normal')
print()
print('  SELESAI.')
