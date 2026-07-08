"""
src/ner_entity_extractor.py
============================
NER (Named Entity Recognition) berbasis Rule-Based Regex untuk domain kemah.

Entitas yang dideteksi:
  • LOC   — Nama lokasi / tempat kemah (Gunung X, Bukit Y, Telaga Z, dll)
  • ORG   — Nama organisasi (TNGM, Perhutani, Komunitas Pendaki, dll)
  • PROD  — Produk / peralatan camping (tenda dome, sleeping bag, dll)
  • PRICE — Harga / biaya (Rp 25.000, 15rb, gratis, dll)
  • TIME  — Waktu / durasi (3 jam, sabtu malam, Januari 2024, dll)
  • ASPECT— Aspek penilaian kemah (pemandangan, fasilitas, kebersihan, akses jalan, dll)

Output:
  • Fungsi predict() → list of dict (start, end, label, text)
  • Model disimpan sebagai object terserialisi joblib
"""

import re
import json
import joblib
from pathlib import Path
from typing import Optional

# ── Konfigurasi Path ──────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / 'models' / 'ner_model.joblib'


# ─────────────────────────────────────────────────────────────────────────────
# Pola Regex per Entitas
# ─────────────────────────────────────────────────────────────────────────────

# LOC — Nama lokasi / tempat kemah
LOC_PREFIXES = (
    r"Gunung|Bukit|Telaga|Danau|Embung|Waduk|Curug|Pantai|Lereng|Basecamp|"
    r"Camping Ground|Camp Area|Camping Area|Situs"
)
# Nama diri: huruf kapital diikuti huruf kecil (Title Case)
LOC_NAME = r"[A-Z][a-z]+"
# Kata-kata yang TIDAK boleh menjadi bagian nama LOC
LOC_STOP = r"(?!\s+(?:sangat|menyenangkan|indah|via|ke|di|dari|dan|harganya|menjaga|ini|ku|kami|kita|kamu|nya|yang|ada|tidak|tapi|sudah|bisa|keren|bagus|cocok|untuk))"

LOC_PATTERNS = [
    # "Gunung Merbabu", "Telaga Dringo", "Bukit Sikunir" — prefix + 1 nama kapital
    rf"(?:{LOC_PREFIXES})\s+{LOC_NAME}{LOC_STOP}",
    # Prefix + 2 nama kapital berurutan (Patak Banteng, Camping Ground Taruna Jaya)
    rf"(?:{LOC_PREFIXES})\s+{LOC_NAME}\s+{LOC_NAME}{LOC_STOP}",
    # Nama kota/wilayah standalone yang umumnya dikenal
    r"\b(?:Dieng|Wonosobo|Magelang|Banjarnegara|Temanggung|Kendal|"
    r"Salatiga|Ungaran|Boyolali|Karanganyar|Sleman|Bantul)\b",
    # Pos pendakian numerik: "Pos 1", "Pos 2"
    r"\bPos\s+\d+\b",
    # Jalur via: "via Selo", "via Wekas", "via Patak Banteng"
    r"(?<=via\s)[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?",
]

# ORG — Organisasi
ORG_PATTERNS = [
    r"\bTNGM\b",
    r"\bBPBD\b",
    r"\bSAR\b",
    r"Perhutani(?:\s+\w+)?",
    r"Balai\s+(?:Taman\s+Nasional|TNMB|TNGM)(?:\s+\w+){0,3}",
    r"Komunitas\s+(?:Pendaki|Pecinta\s+Alam|Mapala)(?:\s+\w+){0,3}",
    r"Mapala\s+\w+",
]

# PROD — Produk / peralatan camping
PROD_PATTERNS = [
    r"\b(?:tenda|dome)\s+(?:dome|pramuka|kapasitas\s+\d+\s+orang|ridge)?\b",
    r"\b(?:sleeping\s+bag|matras|hammock|headlamp|senter)\b",
    r"\b(?:kompor\s+(?:lapangan|portable|gas)|kompor)\b",
    r"\b(?:nesting|mess\s+tin)\b",
    r"\b(?:fly\s+sheet|flysheet)\b",
    r"\b(?:trekking\s+pole|treking\s+pole|hiking\s+pole)\b",
    r"\b(?:power\s+bank|powerbank)\b",
    r"\b(?:rain\s+coat|raincoat|jas\s+hujan)\b",
    r"\b(?:galon\s+air|botol\s+minum|hydration\s+pack)\b",
    r"\b(?:gas\s+(?:kaleng|portable)|gas)\b",
    r"\b(?:DSLR|mirrorless|kamera\s+(?:DSLR|mirrorless|action))\b",
    r"\b(?:carrier|daypack|tas\s+gunung)\b",
    r"\bP3K\b",
]

# PRICE — Harga / biaya
PRICE_PATTERNS = [
    r"Rp\.?\s*[\d.,]+(?:\s*(?:ribu|rb|juta|jt|per\s+(?:orang|malam|hari|motor|mobil)))?\b",
    r"\b\d+(?:[.,]\d+)*\s*(?:ribu|rb|juta|jt|k)\b",
    r"\b\d+(?:[.,]\d+)*\s*(?:000)\b",  # format 15.000 atau 50000
    r"\b(?:gratis|free|tidak\s+berbayar|tanpa\s+biaya)\b",
    r"HTM(?:\s+\w+){0,3}\s+\d+(?:[.,]\d+)*(?:\s*(?:ribu|rb))?",
    r"\b(?:tiket|karcis|retribusi)\s+(?:masuk\s+)?(?:Rp\.?\s*)?[\d.,]+(?:\s*(?:ribu|rb))?\b",
]

# TIME — Waktu / durasi
TIME_PATTERNS = [
    r"\b\d+\s*(?:jam|menit|detik)\b",
    r"\b\d+\s*(?:hari|malam|minggu|bulan|tahun)\b",
    r"\b\d+\s+hari\s+\d+\s+malam\b",
    r"\b(?:pukul|jam)\s+\d{1,2}[:.]\d{2}\b",
    r"\b\d{1,2}[:.]\d{2}\b",
    r"\b(?:Senin|Selasa|Rabu|Kamis|Jumat|Sabtu|Minggu)\b",
    r"\b(?:pagi|siang|sore|malam|subuh|dini\s+hari)\b",
    r"\b(?:Januari|Februari|Maret|April|Mei|Juni|Juli|Agustus|September|Oktober|November|Desember)\s+\d{4}\b",
    r"\b(?:weekend|weekday|akhir\s+pekan)\b",
    r"\b(?:musim\s+(?:hujan|kemarau|panas|dingin))\b",
    r"\b(?:kemarin|hari\s+ini|besok|lusa)\b",
]

# ASPECT — Aspek Penilaian Kemah
ASPECT_PATTERNS = [
    r"\b(?:pemandangan|view|panorama)\b",
    r"\b(?:fasilitas|toilet|kamar\s+mandi|mushola|tempat\s+parkir|parkir(?:an)?|colokan|listrik)\b",
    r"\b(?:harga|biaya|tiket|htm|tarif)\b",
    r"\b(?:pelayanan|layanan|pengelola|staf|penjaga)\b",
    r"\b(?:akses(?: jalan)?|jalan(?:an)?|rute|jalur)\b",
    r"\b(?:kebersihan|bersih|kotor|sampah)\b",
    r"\b(?:keamanan|aman|rawan|penjagaan)\b",
    r"\b(?:suasana|udara|cuaca|lingkungan)\b",
    r"\b(?:kapasitas|luas|tempat|area)\b"
]

# ─────────────────────────────────────────────────────────────────────────────
# Kelas Utama: RuleBasedNER
# ─────────────────────────────────────────────────────────────────────────────

class RuleBasedNER:
    """
    NER berbasis pola regex untuk domain perkemahan Jawa Tengah & DIY.
    
    Mendukung deteksi 5 entitas: LOC, ORG, PROD, PRICE, TIME.
    """

    def __init__(self):
        self.patterns: dict[str, list] = {}
        self._build_patterns()

    def _build_patterns(self):
        """Kompilasi semua pola regex menjadi compiled pattern objects."""
        self.patterns = {
            'LOC':    [re.compile(p, re.IGNORECASE) for p in LOC_PATTERNS],
            'ORG':    [re.compile(p, re.IGNORECASE) for p in ORG_PATTERNS],
            'PROD':   [re.compile(p, re.IGNORECASE) for p in PROD_PATTERNS],
            'PRICE':  [re.compile(p, re.IGNORECASE) for p in PRICE_PATTERNS],
            'TIME':   [re.compile(p, re.IGNORECASE) for p in TIME_PATTERNS],
            'ASPECT': [re.compile(p, re.IGNORECASE) for p in ASPECT_PATTERNS],
        }

    def predict(self, text: str) -> list[dict]:
        """
        Deteksi entitas dalam teks.

        Args:
            text: Teks ulasan kemah.

        Returns:
            List of dict: [{'start': int, 'end': int, 'label': str, 'text': str}, ...]
            Diurutkan berdasarkan posisi awal (start).
        """
        entities = []
        covered = []  # track covered spans to avoid overlap

        for label, compiled_pats in self.patterns.items():
            for pat in compiled_pats:
                for m in pat.finditer(text):
                    start, end = m.start(), m.end()
                    # Cek overlap dengan entitas yang sudah ada
                    overlap = any(
                        not (end <= cs or start >= ce)
                        for cs, ce in covered
                    )
                    if not overlap:
                        entities.append({
                            'start': start,
                            'end':   end,
                            'label': label,
                            'text':  m.group().strip(),
                        })
                        covered.append((start, end))

        entities.sort(key=lambda x: x['start'])
        return entities

    def predict_bio(self, text: str) -> list[tuple[str, str]]:
        """
        Tokenisasi sederhana + BIO labeling untuk teks.

        Returns:
            List of (token, BIO_label) pairs.
        """
        # Tokenisasi sederhana (split by whitespace + punctuation)
        tokens = re.findall(r'\S+', text)
        entities = self.predict(text)

        # Build offset index per token
        token_spans = []
        offset = 0
        for tok in tokens:
            start_idx = text.find(tok, offset)
            end_idx   = start_idx + len(tok)
            token_spans.append((tok, start_idx, end_idx))
            offset = end_idx

        # Assign BIO labels
        result = []
        for tok, ts, te in token_spans:
            label = 'O'
            for ent in entities:
                if ts >= ent['start'] and te <= ent['end']:
                    # Cek apakah token pertama dari entitas (B-) atau lanjutan (I-)
                    if ts == ent['start'] or (ts > ent['start'] and label == 'O'):
                        prefix = 'B' if ts == ent['start'] else 'I'
                        label = f"{prefix}-{ent['label']}"
                    break
            result.append((tok, label))

        return result

    def evaluate(self, tsv_path) -> dict:
        """
        Evaluasi model terhadap dataset BIO TSV.

        Args:
            tsv_path: Path ke file TSV (format: token\\tlabel, kalimat dipisah baris kosong)

        Returns:
            Dict berisi metrik: token_accuracy, precision, recall, f1 per label.
        """
        from collections import defaultdict

        sentences = self._load_tsv(tsv_path)
        y_true_all, y_pred_all = [], []

        for tokens_labels in sentences:
            tokens = [t for t, _ in tokens_labels]
            true_labels = [l for _, l in tokens_labels]

            text = ' '.join(tokens)
            bio_pred = self.predict_bio(text)

            pred_labels = [l for _, l in bio_pred]

            # Pad/trim jika panjang tidak sama
            min_len = min(len(true_labels), len(pred_labels))
            y_true_all.extend(true_labels[:min_len])
            y_pred_all.extend(pred_labels[:min_len])

        # Token-level accuracy
        correct = sum(t == p for t, p in zip(y_true_all, y_pred_all))
        token_acc = correct / len(y_true_all) if y_true_all else 0.0

        # Per-label precision, recall, F1
        label_set = sorted(set(y_true_all + y_pred_all) - {'O'})
        metrics = {}
        for label in label_set:
            tp = sum(t == p == label for t, p in zip(y_true_all, y_pred_all))
            fp = sum(p == label and t != label for t, p in zip(y_true_all, y_pred_all))
            fn = sum(t == label and p != label for t, p in zip(y_true_all, y_pred_all))
            prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            rec  = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1   = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
            metrics[label] = {'precision': round(prec, 4), 'recall': round(rec, 4), 'f1': round(f1, 4),
                               'support': int(tp + fn)}

        # Macro average
        if metrics:
            macro_p = sum(v['precision'] for v in metrics.values()) / len(metrics)
            macro_r = sum(v['recall']    for v in metrics.values()) / len(metrics)
            macro_f = sum(v['f1']        for v in metrics.values()) / len(metrics)
        else:
            macro_p = macro_r = macro_f = 0.0

        return {
            'token_accuracy': round(token_acc, 4),
            'macro_precision': round(macro_p, 4),
            'macro_recall':    round(macro_r, 4),
            'macro_f1':        round(macro_f, 4),
            'per_label':       metrics,
            'total_tokens':    len(y_true_all),
        }

    @staticmethod
    def _load_tsv(tsv_path) -> list[list[tuple[str, str]]]:
        """Load dataset TSV BIO ke list of sentences."""
        path = Path(tsv_path)
        sentences, current = [], []
        for line in path.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line:
                if current:
                    sentences.append(current)
                    current = []
            elif '\t' in line:
                parts = line.split('\t')
                if len(parts) >= 2:
                    current.append((parts[0], parts[1]))
        if current:
            sentences.append(current)
        return sentences

    def save(self, path=MODEL_PATH):
        """Simpan model ke file joblib."""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, str(path))
        print(f"[NER] Model disimpan: {path}")

    @classmethod
    def load(cls, path=MODEL_PATH) -> 'RuleBasedNER':
        """Muat model dari file joblib."""
        return joblib.load(str(path))


# ─────────────────────────────────────────────────────────────────────────────
# CLI / Quick Demo
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    ner = RuleBasedNER()

    demo_texts = [
        "Camping di Gunung Merbabu via Selo sangat menyenangkan, tiket masuk Rp 25.000 per orang.",
        "Sewa sleeping bag dan tenda dome di Basecamp Prau harganya 50 ribu semalam.",
        "TNGM menetapkan kuota 500 pendaki per hari untuk Gunung Merapi.",
        "Butuh 3 jam dari Telaga Dringo ke puncak Bukit Sikunir, mulai subuh.",
        "Perhutani menjaga kawasan ini dengan baik, gratis masuk tapi ada parkir 5 ribu.",
    ]

    print('=' * 65)
    print('  DEMO: Rule-Based NER — Kemah Finder')
    print('=' * 65)
    for text in demo_texts:
        print(f'\nTeks: "{text}"')
        entities = ner.predict(text)
        if entities:
            for ent in entities:
                print(f"  [{ent['label']}] '{ent['text']}' (pos {ent['start']}-{ent['end']})")
        else:
            print("  (tidak ada entitas terdeteksi)")

    # Simpan model
    ner.save()
    print(f'\n[OK] Model disimpan ke: {MODEL_PATH}')
