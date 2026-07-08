import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
# ============================================================
# SOAL 04: NER, BIO Tagging, POS/HMM — Sistem Kemah Finder
# ============================================================
# Project  : UAS NLP — Rekomendasi Tempat Kemah Jawa Tengah & DIY
# Entitas  : LOC, ORG, PROD, PRICE, TIME
# Metode   : Rule-Based Regex NER + konsep POS/HMM
# Dataset  : data/ner/ner_dataset.tsv (150 kalimat BIO tagged)
# ============================================================

# %% [markdown]
# # SOAL 04 – Modeling NER, BIO Tagging, dan POS/HMM
# ## Sistem Rekomendasi Tempat Kemah (UAS NLP)

# %% -- IMPORT -------------------------------------------------------------
import re
import sys
import json
import warnings
import numpy as np
import pandas as pd
from pathlib import Path
from collections import Counter, defaultdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

import joblib

warnings.filterwarnings('ignore')

BASE_DIR  = Path(__file__).resolve().parent.parent
TSV_PATH  = BASE_DIR / 'data' / 'ner' / 'ner_dataset.tsv'
ENT_PATH  = BASE_DIR / 'data' / 'ner' / 'ner_entities.json'
EVAL_PATH = BASE_DIR / 'data' / 'ner' / 'ner_evaluation.json'
MODEL_PATH = BASE_DIR / 'models' / 'ner_model.joblib'
GEN_SCRIPT = BASE_DIR / 'data' / 'ner' / 'generate_ner_dataset.py'

# Tambah src/ ke path
sys.path.insert(0, str(BASE_DIR / 'src'))
from ner_entity_extractor import RuleBasedNER

print('=' * 70)
print('  SOAL 04 — NER, BIO Tagging, dan POS/HMM')
print('  Project: Kemah Finder (UAS NLP)')
print('=' * 70)

# %% [markdown]
# ---
# ## LANGKAH 1: Penyiapan Dataset BIO

# %% -- 1A. GENERATE DATASET (jika belum ada) -----------------------------
print('\n-- [1A] GENERATE / LOAD DATASET BIO --------------------------------')
if not TSV_PATH.exists():
    print('  Dataset belum ada, generate sekarang...')
    import importlib.util
    spec = importlib.util.spec_from_file_location("gen_ner", str(GEN_SCRIPT))
    gen_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen_mod)
else:
    print(f'  Dataset sudah ada: {TSV_PATH}')

# %% -- 1B. LOAD & PARSING DATASET ----------------------------------------
print('\n-- [1B] LOAD & ANALISIS DATASET -------------------------------------')
sentences = RuleBasedNER._load_tsv(TSV_PATH)
print(f'  Total kalimat    : {len(sentences)}')

all_tokens = [(tok, lbl) for sent in sentences for tok, lbl in sent]
all_labels = [lbl for _, lbl in all_tokens]
total_tokens = len(all_tokens)
print(f'  Total token      : {total_tokens}')
print(f'  Token "O"        : {all_labels.count("O")} ({all_labels.count("O")/total_tokens*100:.1f}%)')

# Distribusi label
label_counts = Counter(all_labels)
print(f'\n  Distribusi Label:')
for lbl in sorted(label_counts.keys()):
    bar = '█' * int(label_counts[lbl] / max(label_counts.values()) * 30)
    print(f'    {lbl:<10} {bar} ({label_counts[lbl]})')

# Distribusi per tipe entitas
entity_types = defaultdict(int)
for lbl in all_labels:
    if lbl != 'O' and '-' in lbl:
        entity_types[lbl.split('-')[1]] += 1
print(f'\n  Frekuensi Entitas:')
for etype, cnt in sorted(entity_types.items(), key=lambda x: -x[1]):
    bar = '█' * int(cnt / max(entity_types.values()) * 20)
    print(f'    {etype:<10} {bar} ({cnt})')

# %% -- 1C. CONTOH KALIMAT BIO --------------------------------------------
print('\n-- [1C] CONTOH KALIMAT BIO TAGGED ----------------------------------')
print('  (5 kalimat pertama dengan entitas non-O)')
shown = 0
for sent in sentences:
    labels_in_sent = [lbl for _, lbl in sent if lbl != 'O']
    if labels_in_sent and shown < 5:
        print(f'\n  Kalimat #{shown+1}:')
        for tok, lbl in sent:
            marker = f'[{lbl}]' if lbl != 'O' else ''
            print(f'    {tok:<20} {lbl:<12} {marker}')
        shown += 1

# %% [markdown]
# ---
# ## LANGKAH 2: Konsep BIO Tagging, POS Tagging, dan HMM

# %% -- 2A. PENJELASAN BIO TAGGING ----------------------------------------
print('\n-- [2A] KONSEP BIO TAGGING ------------------------------------------')
print("""
  Format BIO (Beginning-Inside-Outside):
  
  B-TYPE : Token PERTAMA dari entitas bertipe TYPE
  I-TYPE : Token LANJUTAN (ke-2, ke-3, dst.) dari entitas bertipe TYPE
  O      : Token di luar entitas mana pun (Outside)
  
  Contoh:
  +--------------+----------------------------------------------+
  | Token        | Label                                        |
  +--------------+----------------------------------------------+
  | Camping      | O         ← bukan entitas                    |
  | di           | O                                            |
  | Gunung       | B-LOC     ← AWAL entitas LOC "Gunung Prau"  |
  | Prau         | I-LOC     ← LANJUTAN entitas LOC             |
  | via          | O                                            |
  | Dieng        | B-LOC     ← entitas LOC baru "Dieng"        |
  | HTM          | O                                            |
  | Rp           | B-PRICE   ← AWAL entitas PRICE "Rp 25.000"  |
  | 25.000       | I-PRICE   ← LANJUTAN entitas PRICE           |
  +--------------+----------------------------------------------+
  
  Kalimat: "Camping di Gunung Prau via Dieng HTM Rp 25.000"
""")

# %% -- 2B. PENJELASAN POS TAGGING ----------------------------------------
print('\n-- [2B] KONSEP POS TAGGING ------------------------------------------')
print("""
  Part-of-Speech (POS) Tagging: pelabelan kategori gramatikal setiap token.
  
  Tag POS umum dalam Bahasa Indonesia:
  +--------+-----------------------------------------------------+
  | Tag    | Deskripsi                                           |
  +--------+-----------------------------------------------------+
  | NN     | Nomina / Kata Benda (gunung, tenda, harga)         |
  | NNP    | Nomina Proper / Nama Diri (Merbabu, Dieng)         |
  | VB     | Verba / Kata Kerja (mendaki, camping, sewa)        |
  | JJ     | Adjektiva / Kata Sifat (indah, bersih, murah)     |
  | RB     | Adverbia / Kata Keterangan (sangat, sekali)        |
  | CD     | Cardinal / Angka (25.000, 3, lima)                 |
  | IN     | Preposisi / Kata Depan (di, dari, ke, via)        |
  | CC     | Konjungsi (dan, atau, tapi, tetapi)               |
  +--------+-----------------------------------------------------+
  
  Kaitan POS ↔ NER:
  • Token bertag NNP → kandidat kuat entitas LOC/ORG
  • Token bertag CD  → kandidat kuat entitas PRICE/TIME
  • Token bertag NN diikuti NNP → pola "Gunung [nama]" = LOC
""")

# %% -- 2C. PENJELASAN HMM ------------------------------------------------
print('\n-- [2C] KONSEP HIDDEN MARKOV MODEL (HMM) UNTUK NER ------------------')
print("""
  HMM adalah model probabilistik untuk sequence labeling.
  
  Komponen HMM:
  • π  : Distribusi probabilitas state awal P(label_0)
  • A  : Matriks transisi P(label_t | label_{t-1})
  • B  : Matriks emisi P(token_t | label_t)
  
  Decoding: Algoritma Viterbi
  Viterbi mencari urutan label tersembunyi yang paling mungkin
  menghasilkan urutan token yang diamati.
  
  Contoh Probabilitas Transisi (disederhanakan):
  +----------+------+-------+-------+---------+--------+------+
  |          |  O   | B-LOC | I-LOC | B-PRICE | B-PROD | ...  |
  +----------+------+-------+-------+---------+--------+------+
  |  O       | 0.80 | 0.08  | 0.00  | 0.06    | 0.04   | ...  |
  |  B-LOC   | 0.30 | 0.00  | 0.70  | 0.00    | 0.00   | ...  |
  |  I-LOC   | 0.40 | 0.00  | 0.55  | 0.00    | 0.00   | ...  |
  |  B-PRICE | 0.40 | 0.00  | 0.00  | 0.00    | 0.00   | ...  |
  +----------+------+-------+-------+---------+--------+------+
  
  Catatan: Dalam sistem ini kami menggunakan Rule-Based NER
  (lebih tepat untuk domain terbatas & tidak butuh data latih besar).
  HMM lebih cocok untuk corpus besar dengan anotasi lengkap.
""")

# %% -- 2D. HMM ESTIMASI EMPIRIS DARI DATASET -----------------------------
print('\n-- [2D] ESTIMASI EMPIRIS TRANSISI DARI DATASET ----------------------')
# Hitung matriks transisi label dari dataset
transition_counts = defaultdict(lambda: defaultdict(int))
prev_label = None
for sent in sentences:
    prev_label = '<START>'
    for tok, lbl in sent:
        transition_counts[prev_label][lbl] += 1
        prev_label = lbl
    transition_counts[prev_label]['<END>'] += 1

# Tampilkan top transitions
print('  Top-10 transisi label (dari → ke : count):')
all_trans = []
for src, dests in transition_counts.items():
    for dst, cnt in dests.items():
        all_trans.append((src, dst, cnt))
all_trans.sort(key=lambda x: -x[2])
for src, dst, cnt in all_trans[:10]:
    print(f'    {src:<12} → {dst:<12} : {cnt}')

# %% [markdown]
# ---
# ## LANGKAH 3: Inisialisasi dan Pelatihan Model NER

# %% -- 3A. INISIALISASI MODEL ---------------------------------------------
print('\n-- [3A] INISIALISASI MODEL RULE-BASED NER ---------------------------')
ner = RuleBasedNER()
print('  Model RuleBasedNER berhasil diinisialisasi')
print(f'  Tipe entitas: {list(ner.patterns.keys())}')
for label, pats in ner.patterns.items():
    print(f'  {label}: {len(pats)} pola regex')

# %% -- 3B. DEMO PREDIKSI -------------------------------------------------
print('\n-- [3B] DEMO PREDIKSI NER -------------------------------------------')
demo_texts = [
    "Camping di Gunung Merbabu via Selo sangat menyenangkan, tiket masuk Rp 25.000 per orang.",
    "Sewa sleeping bag dan tenda dome di Basecamp Prau harganya 50 ribu semalam.",
    "TNGM menetapkan kuota 500 pendaki per hari untuk Gunung Merapi.",
    "Butuh 3 jam dari Telaga Dringo ke puncak Bukit Sikunir, mulai subuh.",
    "Perhutani menjaga kawasan ini dengan baik, gratis masuk tapi bayar parkir 5 ribu.",
]

for i, text in enumerate(demo_texts, 1):
    print(f'\n  Teks #{i}: "{text}"')
    entities = ner.predict(text)
    if entities:
        for ent in entities:
            print(f'    [{ent["label"]}] "{ent["text"]}"')
    else:
        print('    (tidak ada entitas terdeteksi)')

# %% -- 3C. DEMO BIO PREDICTION -------------------------------------------
print('\n-- [3C] DEMO BIO LABELING PER TOKEN ---------------------------------')
sample_text = "Camping di Gunung Prau via Dieng HTM Rp 25.000 per orang, sewa sleeping bag 50 ribu."
print(f'  Teks: "{sample_text}"')
bio_result = ner.predict_bio(sample_text)
print(f'\n  {"Token":<20} {"Label":<12}')
print('  ' + '-' * 35)
for tok, lbl in bio_result:
    marker = '←' if lbl != 'O' else ''
    print(f'  {tok:<20} {lbl:<12} {marker}')

# %% [markdown]
# ---
# ## LANGKAH 4: Evaluasi Model NER

# %% -- 4A. EVALUASI KUANTITATIF -------------------------------------------
print('\n-- [4A] EVALUASI MODEL NER TERHADAP DATASET -------------------------')
eval_results = ner.evaluate(TSV_PATH)

print(f'\n  Token Accuracy   : {eval_results["token_accuracy"]:.4f} ({eval_results["token_accuracy"]*100:.2f}%)')
print(f'  Macro Precision  : {eval_results["macro_precision"]:.4f}')
print(f'  Macro Recall     : {eval_results["macro_recall"]:.4f}')
print(f'  Macro F1-Score   : {eval_results["macro_f1"]:.4f}')
print(f'  Total Token Eval : {eval_results["total_tokens"]}')

print(f'\n  {"Label":<12} {"Precision":>10} {"Recall":>10} {"F1":>10} {"Support":>10}')
print('  ' + '-' * 55)
for label, m in sorted(eval_results['per_label'].items()):
    print(f'  {label:<12} {m["precision"]:>10.4f} {m["recall"]:>10.4f} {m["f1"]:>10.4f} {m["support"]:>10}')

# %% -- 4B. VISUALISASI DISTRIBUSI ENTITAS --------------------------------
print('\n-- [4B] VISUALISASI DISTRIBUSI ENTITAS DATASET ----------------------')
# Hitung distribusi per entitas type dari dataset
entity_dist = {}
for label in label_counts:
    if label != 'O' and '-' in label:
        etype = label.split('-')[1]
        entity_dist[etype] = entity_dist.get(etype, 0) + label_counts[label]

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle('Analisis Dataset NER — Kemah Finder', fontsize=13, fontweight='bold')

# Plot 1: Distribusi entitas
colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6']
ax = axes[0]
if entity_dist:
    bars = ax.bar(entity_dist.keys(), entity_dist.values(), color=colors[:len(entity_dist)], edgecolor='white', linewidth=1.2)
    ax.set_title('Distribusi Tipe Entitas', fontsize=11)
    ax.set_xlabel('Tipe Entitas')
    ax.set_ylabel('Jumlah Token')
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, f'{int(bar.get_height())}',
                ha='center', fontsize=9, fontweight='bold')

# Plot 2: Distribusi label BIO
ax2 = axes[1]
top_labels = {k: v for k, v in sorted(label_counts.items(), key=lambda x: -x[1]) if k != 'O'}
top_labels_display = dict(list(top_labels.items())[:10])
ax2.barh(list(top_labels_display.keys()), list(top_labels_display.values()),
         color='#3498db', alpha=0.8, edgecolor='white')
ax2.set_title('Distribusi Label BIO (top-10)', fontsize=11)
ax2.set_xlabel('Frekuensi')
for i, v in enumerate(top_labels_display.values()):
    ax2.text(v + 0.5, i, str(v), va='center', fontsize=9)

plt.tight_layout()
fig0_path = Path(__file__).parent / 'fig7_ner_distribution.png'
plt.savefig(fig0_path, dpi=150, bbox_inches='tight')
plt.close()
print(f'  Visualisasi distribusi disimpan: {fig0_path.name}')

# %% -- 4C. VISUALISASI PERFORMA PER LABEL ---------------------------------
print('\n-- [4C] VISUALISASI PERFORMA PER LABEL ------------------------------')
if eval_results['per_label']:
    labels_eval = list(eval_results['per_label'].keys())
    precs = [eval_results['per_label'][l]['precision'] for l in labels_eval]
    recs  = [eval_results['per_label'][l]['recall']    for l in labels_eval]
    f1s   = [eval_results['per_label'][l]['f1']        for l in labels_eval]

    x = np.arange(len(labels_eval))
    width = 0.25

    fig2, ax = plt.subplots(figsize=(12, 5))
    bars1 = ax.bar(x - width, precs, width, label='Precision', color='#3498db', alpha=0.85)
    bars2 = ax.bar(x,         recs,  width, label='Recall',    color='#2ecc71', alpha=0.85)
    bars3 = ax.bar(x + width, f1s,   width, label='F1-Score',  color='#e74c3c', alpha=0.85)

    ax.set_title('Evaluasi NER per Label (Precision / Recall / F1)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Label BIO')
    ax.set_ylabel('Score')
    ax.set_xticks(x)
    ax.set_xticklabels(labels_eval, rotation=30, ha='right')
    ax.set_ylim(0, 1.15)
    ax.legend()
    ax.axhline(eval_results['macro_f1'], color='gray', linestyle='--', linewidth=1,
               label=f'Macro F1: {eval_results["macro_f1"]:.4f}')
    ax.legend(loc='upper right')

    # Annotate bars
    for bar in bars3:
        if bar.get_height() > 0:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                    f'{bar.get_height():.2f}', ha='center', fontsize=7.5)

    plt.tight_layout()
    fig2_path = Path(__file__).parent / 'fig8_ner_performance.png'
    plt.savefig(fig2_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'  Visualisasi performa disimpan: {fig2_path.name}')

# %% [markdown]
# ---
# ## LANGKAH 5: Error Analysis (5 Contoh)

# %% -- 5A. ERROR ANALYSIS -------------------------------------------------
print('\n-- [5A] ERROR ANALYSIS — 5 CONTOH KESALAHAN PREDIKSI ---------------')

errors_found = []
for sent in sentences:
    tokens    = [t for t, _ in sent]
    true_lbls = [l for _, l in sent]
    text      = ' '.join(tokens)
    pred_bio  = ner.predict_bio(text)
    pred_lbls = [l for _, l in pred_bio]

    min_len = min(len(true_lbls), len(pred_lbls))
    for i in range(min_len):
        if true_lbls[i] != pred_lbls[i]:
            errors_found.append({
                'sentence': text,
                'token':    tokens[i],
                'true':     true_lbls[i],
                'pred':     pred_lbls[i],
                'context':  tokens[max(0, i-2): min(len(tokens), i+3)],
            })
    if len(errors_found) >= 20:
        break

print(f'  Total kesalahan token ditemukan (sampel): {len(errors_found)}')

# Tampilkan 5 unik examples
seen_sents = set()
shown_errors = []
for err in errors_found:
    key = (err['sentence'][:50], err['token'])
    if key not in seen_sents and len(shown_errors) < 5:
        seen_sents.add(key)
        shown_errors.append(err)

for i, err in enumerate(shown_errors, 1):
    print(f'\n  Error #{i}:')
    print(f'    Kalimat : "{err["sentence"][:80]}..."' if len(err["sentence"]) > 80 else f'    Kalimat : "{err["sentence"]}"')
    print(f'    Token   : "{err["token"]}"')
    print(f'    Konteks : {err["context"]}')
    print(f'    True    : {err["true"]}')
    print(f'    Pred    : {err["pred"]}')

print("""
  Analisis Umum Penyebab Error:
  1. TOKENISASI TIDAK PRESISI — split(' ') sederhana tidak menangani
     tanda baca melekat (25.000, dll.) sehingga boundary token bisa bergeser.
  2. AMBIGUITAS LOC — nama kota umum (Wonosobo, Solo) bisa non-entitas
     tapi pola regex selalu menandai sebagai LOC.
  3. PRICE MULTI-TOKEN — "15 ribu per orang" mencakup 4 token tapi pola
     regex hanya menangkap 2 token, sehingga sisa token berlabel O (false neg.).
  4. OVERLAP PATTERN — "tenda dome" bisa masuk PROD, tapi jika diikuti
     kalimat lain, regex mungkin menangkap terlalu banyak token (I-PROD berlebih).
  5. ABSENSI KONTEKS — regex tidak paham konteks kalimat sehingga kata
     "malam" bisa TIME atau bukan tergantung kalimat.
""")

# %% [markdown]
# ---
# ## LANGKAH 6: Simpan Model & Hasil Evaluasi

# %% -- 6A. SIMPAN MODEL ----------------------------------------------------
print('\n-- [6A] SIMPAN MODEL NER --------------------------------------------')
ner.save(MODEL_PATH)
print(f'  Model tersimpan: {MODEL_PATH}')

# Verifikasi load
ner_loaded = RuleBasedNER.load(MODEL_PATH)
test_pred = ner_loaded.predict("Gunung Merbabu via Selo HTM Rp 25.000")
print(f'  Verifikasi load — prediksi "Gunung Merbabu via Selo HTM Rp 25.000":')
for e in test_pred:
    print(f'    [{e["label"]}] "{e["text"]}"')
print('  [OK] Model berhasil dimuat ulang')

# %% -- 6B. SIMPAN EVALUASI JSON --------------------------------------------
print('\n-- [6B] SIMPAN HASIL EVALUASI ---------------------------------------')
eval_output = {
    'model_type': 'RuleBasedNER',
    'method': 'Regex Pattern Matching',
    'dataset': {
        'file': 'data/ner/ner_dataset.tsv',
        'total_sentences': len(sentences),
        'total_tokens': eval_results['total_tokens'],
        'entity_distribution': entity_dist,
    },
    'metrics': {
        'token_accuracy': eval_results['token_accuracy'],
        'macro_precision': eval_results['macro_precision'],
        'macro_recall': eval_results['macro_recall'],
        'macro_f1': eval_results['macro_f1'],
        'per_label': eval_results['per_label'],
    },
    'error_analysis': {
        'total_errors_sampled': len(errors_found),
        'top_error_causes': [
            'Tokenisasi boundary tidak presisi (tanda baca melekat)',
            'Ambiguitas nama kota umum sebagai LOC',
            'PRICE multi-token tidak tertangkap penuh',
            'Overlap pattern antar entitas',
            'Regex tidak paham konteks kalimat',
        ],
    },
    'model_saved': str(MODEL_PATH),
}
EVAL_PATH.write_text(json.dumps(eval_output, ensure_ascii=False, indent=2), encoding='utf-8')
print(f'  Evaluasi tersimpan: {EVAL_PATH}')

# %% -- RINGKASAN AKHIR -----------------------------------------------------
print('\n' + '=' * 70)
print('  RINGKASAN SOAL 04')
print('=' * 70)
print(f"""
  ✓ Dataset BIO   : {len(sentences)} kalimat, {eval_results["total_tokens"]} token
  ✓ Tipe Entitas  : LOC, ORG, PROD, PRICE, TIME
  ✓ Model         : RuleBasedNER (regex pattern matching)
  ✓ Token Acc.    : {eval_results["token_accuracy"]*100:.2f}%
  ✓ Macro F1      : {eval_results["macro_f1"]:.4f}
  ✓ Model saved   : models/ner_model.joblib
  ✓ Eval saved    : data/ner/ner_evaluation.json
""")

