# NER Dataset Generator — BIO Tagging untuk Domain Kemah
# Script ini membuat ner_dataset.tsv dari kalimat manual + kalimat dari corpus
# Output: data/ner/ner_dataset.tsv (format: token\tlabel, kalimat dipisahkan baris kosong)

import re
import json
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CORPUS_PATH = BASE_DIR / 'data' / 'raw' / 'corpus_master.csv'
OUTPUT_TSV  = BASE_DIR / 'data' / 'ner' / 'ner_dataset.tsv'
ENTITIES_JSON = BASE_DIR / 'data' / 'ner' / 'ner_entities.json'

# ─────────────────────────────────────────────────────────────────────────────
# Dataset kalimat anotasi manual (kurated dari ulasan kemah)
# Format: list of (kalimat, list_of_(token, label))
# ─────────────────────────────────────────────────────────────────────────────
MANUAL_SENTENCES = [
    # === LOC entities ===
    ([("Kami", "O"), ("mendaki", "O"), ("Gunung", "B-LOC"), ("Merbabu", "I-LOC"), ("via", "O"), ("Selo", "B-LOC"), ("minggu", "B-TIME"), ("lalu", "I-TIME")]),
    ([("Pemandangan", "O"), ("dari", "O"), ("puncak", "O"), ("Gunung", "B-LOC"), ("Prau", "I-LOC"), ("sangat", "O"), ("indah", "O"), ("sekali", "O")]),
    ([("Telaga", "B-LOC"), ("Dringo", "I-LOC"), ("adalah", "O"), ("destinasi", "O"), ("favorit", "O"), ("para", "O"), ("pendaki", "O")]),
    ([("Bukit", "B-LOC"), ("Sikunir", "I-LOC"), ("menawarkan", "O"), ("sunrise", "O"), ("terbaik", "O"), ("di", "O"), ("Dieng", "B-LOC")]),
    ([("Camping", "O"), ("di", "O"), ("Embung", "B-LOC"), ("Manajar", "I-LOC"), ("cocok", "O"), ("untuk", "O"), ("keluarga", "O")]),
    ([("Lokasi", "O"), ("basecamp", "O"), ("Gunung", "B-LOC"), ("Sindoro", "I-LOC"), ("mudah", "O"), ("dijangkau", "O"), ("dari", "O"), ("Wonosobo", "B-LOC")]),
    ([("Pos", "O"), ("1", "O"), ("Gunung", "B-LOC"), ("Sumbing", "I-LOC"), ("ada", "O"), ("warung", "O"), ("yang", "O"), ("menjual", "O"), ("makanan", "O")]),
    ([("Aku", "O"), ("suka", "O"), ("camping", "O"), ("di", "O"), ("Pantai", "B-LOC"), ("Indrayanti", "I-LOC"), ("karena", "O"), ("airnya", "O"), ("biru", "O")]),
    ([("Gunung", "B-LOC"), ("Ungaran", "I-LOC"), ("cocok", "O"), ("untuk", "O"), ("pendaki", "O"), ("pemula", "O")]),
    ([("Dari", "O"), ("Bukit", "B-LOC"), ("Cinta", "I-LOC"), ("kita", "O"), ("bisa", "O"), ("melihat", "O"), ("Rawa", "B-LOC"), ("Pening", "I-LOC")]),

    # === PRICE entities ===
    ([("Tiket", "O"), ("masuk", "O"), ("hanya", "O"), ("Rp", "B-PRICE"), ("25.000", "I-PRICE"), ("per", "I-PRICE"), ("orang", "I-PRICE")]),
    ([("HTM", "O"), ("nya", "O"), ("murah", "O"), ("cuma", "O"), ("15", "B-PRICE"), ("ribu", "I-PRICE"), ("sudah", "O"), ("termasuk", "O"), ("parkir", "O")]),
    ([("Biaya", "O"), ("camping", "O"), ("semalam", "O"), ("Rp", "B-PRICE"), ("50.000", "I-PRICE"), ("sudah", "O"), ("termasuk", "O"), ("tenda", "O")]),
    ([("Harga", "O"), ("tiket", "O"), ("masuk", "O"), ("25rb", "B-PRICE"), ("tapi", "O"), ("worth", "O"), ("it", "O"), ("banget", "O")]),
    ([("Sewa", "O"), ("tenda", "O"), ("dome", "O"), ("Rp", "B-PRICE"), ("100.000", "I-PRICE"), ("per", "I-PRICE"), ("malam", "I-PRICE")]),
    ([("Bayar", "O"), ("parkir", "O"), ("motor", "O"), ("5", "B-PRICE"), ("ribu", "I-PRICE"), ("mobil", "O"), ("10", "B-PRICE"), ("ribu", "I-PRICE")]),
    ([("Gratis", "B-PRICE"), ("masuk", "O"), ("tapi", "O"), ("donasi", "O"), ("seikhlasnya", "O")]),
    ([("Tiket", "O"), ("masuk", "O"), ("free", "B-PRICE"), ("hanya", "O"), ("bayar", "O"), ("parkir", "O"), ("Rp", "B-PRICE"), ("5.000", "I-PRICE")]),
    ([("Retribusi", "O"), ("per", "O"), ("tenda", "O"), ("Rp", "B-PRICE"), ("30.000", "I-PRICE"), ("semalam", "O")]),
    ([("Total", "O"), ("biaya", "O"), ("trip", "O"), ("3", "O"), ("orang", "O"), ("sekitar", "O"), ("300", "B-PRICE"), ("ribu", "I-PRICE")]),

    # === PROD entities ===
    ([("Jangan", "O"), ("lupa", "O"), ("bawa", "O"), ("tenda", "B-PROD"), ("dome", "I-PROD"), ("karena", "O"), ("tidak", "O"), ("ada", "O"), ("sewa", "O")]),
    ([("Saya", "O"), ("pakai", "O"), ("sleeping", "B-PROD"), ("bag", "I-PROD"), ("karena", "O"), ("malamnya", "O"), ("sangat", "O"), ("dingin", "O")]),
    ([("Bawa", "O"), ("kompor", "B-PROD"), ("lapangan", "I-PROD"), ("dan", "O"), ("nesting", "B-PROD"), ("untuk", "O"), ("masak", "O"), ("di", "O"), ("atas", "O")]),
    ([("Hammock", "B-PROD"), ("bisa", "O"), ("dipasang", "O"), ("di", "O"), ("antara", "O"), ("pohon", "O"), ("pinus", "O")]),
    ([("Disarankan", "O"), ("memakai", "O"), ("headlamp", "B-PROD"), ("karena", "O"), ("tidak", "O"), ("ada", "O"), ("penerangan", "O")]),
    ([("Pakai", "O"), ("matras", "B-PROD"), ("yang", "O"), ("tebal", "O"), ("karena", "O"), ("tanah", "O"), ("berbatu", "O")]),
    ([("Bawa", "O"), ("fly", "B-PROD"), ("sheet", "I-PROD"), ("antisipasi", "O"), ("hujan", "O"), ("mendadak", "O")]),
    ([("Sewa", "O"), ("tenda", "B-PROD"), ("pramuka", "I-PROD"), ("di", "O"), ("basecamp", "O"), ("harganya", "O"), ("50", "B-PRICE"), ("ribu", "I-PRICE")]),
    ([("Kamera", "O"), ("DSLR", "B-PROD"), ("sangat", "O"), ("berguna", "O"), ("untuk", "O"), ("mengabadikan", "O"), ("sunrise", "O")]),
    ([("Power", "B-PROD"), ("bank", "I-PROD"), ("wajib", "O"), ("karena", "O"), ("tidak", "O"), ("ada", "O"), ("colokan", "O"), ("listrik", "O")]),

    # === ORG entities ===
    ([("Izin", "O"), ("mendaki", "O"), ("melalui", "O"), ("TNGM", "B-ORG"), ("untuk", "O"), ("Gunung", "B-LOC"), ("Merbabu", "I-LOC")]),
    ([("Pengelola", "O"), ("dari", "O"), ("Perhutani", "B-ORG"), ("sangat", "O"), ("ramah", "O"), ("dan", "O"), ("membantu", "O")]),
    ([("Balai", "B-ORG"), ("Taman", "I-ORG"), ("Nasional", "I-ORG"), ("menyediakan", "O"), ("fasilitas", "O"), ("toilet", "O"), ("umum", "O")]),
    ([("Komunitas", "B-ORG"), ("Pendaki", "I-ORG"), ("Jawa", "I-ORG"), ("Tengah", "I-ORG"), ("rutin", "O"), ("bersih", "O"), ("gunung", "O")]),
    ([("Tim", "O"), ("SAR", "B-ORG"), ("selalu", "O"), ("siaga", "O"), ("di", "O"), ("pos", "O"), ("pendakian", "O")]),

    # === TIME entities ===
    ([("Kami", "O"), ("berangkat", "O"), ("sabtu", "B-TIME"), ("malam", "I-TIME"), ("dan", "O"), ("turun", "O"), ("minggu", "B-TIME"), ("sore", "I-TIME")]),
    ([("Pendakian", "O"), ("membutuhkan", "O"), ("waktu", "O"), ("3", "B-TIME"), ("jam", "I-TIME"), ("dari", "O"), ("basecamp", "O"), ("ke", "O"), ("puncak", "O")]),
    ([("Trip", "O"), ("3", "B-TIME"), ("hari", "I-TIME"), ("2", "I-TIME"), ("malam", "I-TIME"), ("sangat", "O"), ("berkesan", "O")]),
    ([("Sunrise", "O"), ("terbaik", "O"), ("terlihat", "O"), ("pukul", "O"), ("05.30", "B-TIME"), ("sampai", "O"), ("06.00", "B-TIME")]),
    ([("Januari", "B-TIME"), ("2024", "I-TIME"), ("kami", "O"), ("ke", "O"), ("Gunung", "B-LOC"), ("Andong", "I-LOC")]),

    # === Multi-entity sentences ===
    ([("Di", "O"), ("Bukit", "B-LOC"), ("Sikunir", "I-LOC"), ("tiket", "O"), ("masuk", "O"), ("Rp", "B-PRICE"), ("10.000", "I-PRICE"), ("per", "I-PRICE"), ("orang", "I-PRICE")]),
    ([("Gunung", "B-LOC"), ("Prau", "I-LOC"), ("via", "O"), ("Dieng", "B-LOC"), ("HTM", "O"), ("30", "B-PRICE"), ("ribu", "I-PRICE"), ("sudah", "O"), ("murah", "O")]),
    ([("Sewa", "O"), ("sleeping", "B-PROD"), ("bag", "I-PROD"), ("di", "O"), ("basecamp", "O"), ("Gunung", "B-LOC"), ("Sindoro", "I-LOC"), ("Rp", "B-PRICE"), ("25.000", "I-PRICE")]),
    ([("Perhutani", "B-ORG"), ("menjaga", "O"), ("kawasan", "O"), ("Telaga", "B-LOC"), ("Warna", "I-LOC"), ("dengan", "O"), ("baik", "O")]),
    ([("2", "B-TIME"), ("jam", "I-TIME"), ("trekking", "O"), ("dari", "O"), ("Basecamp", "B-LOC"), ("Suroteleng", "I-LOC"), ("ke", "O"), ("puncak", "O")]),
    ([("Bawa", "O"), ("tenda", "B-PROD"), ("dome", "I-PROD"), ("ke", "O"), ("Gunung", "B-LOC"), ("Ungaran", "I-LOC"), ("via", "O"), ("Mawar", "B-LOC")]),
    ([("TNGM", "B-ORG"), ("menutup", "O"), ("jalur", "O"), ("Gunung", "B-LOC"), ("Merapi", "I-LOC"), ("setelah", "O"), ("erupsi", "O")]),
    ([("Tiket", "O"), ("masuk", "O"), ("Embung", "B-LOC"), ("Kledung", "I-LOC"), ("hanya", "O"), ("5", "B-PRICE"), ("ribu", "I-PRICE")]),
    ([("Puncak", "O"), ("Gunung", "B-LOC"), ("Merbabu", "I-LOC"), ("dingin", "O"), ("sekitar", "O"), ("5", "B-TIME"), ("derajat", "I-TIME"), ("di", "O"), ("malam", "O"), ("hari", "O")]),
    ([("Komunitas", "B-ORG"), ("Green", "I-ORG"), ("Camp", "I-ORG"), ("menyediakan", "O"), ("tenda", "B-PROD"), ("gratis", "B-PRICE"), ("untuk", "O"), ("anggota", "O")]),

    # === O-only sentences (no entities) ===
    ([("Sangat", "O"), ("rekomen", "O"), ("untuk", "O"), ("camping", "O"), ("bersama", "O"), ("keluarga", "O")]),
    ([("Cuaca", "O"), ("tiba-tiba", "O"), ("berubah", "O"), ("menjadi", "O"), ("berkabut", "O")]),
    ([("Warung", "O"), ("di", "O"), ("basecamp", "O"), ("jual", "O"), ("mie", "O"), ("instan", "O"), ("dan", "O"), ("kopi", "O"), ("panas", "O")]),
    ([("Pendakian", "O"), ("cukup", "O"), ("menantang", "O"), ("tapi", "O"), ("sangat", "O"), ("memuaskan", "O")]),
    ([("Tidak", "O"), ("disarankan", "O"), ("mendaki", "O"), ("saat", "O"), ("musim", "O"), ("hujan", "O")]),
    ([("Sinyal", "O"), ("telpon", "O"), ("sangat", "O"), ("buruk", "O"), ("di", "O"), ("puncak", "O")]),
    ([("Bintang", "O"), ("malam", "O"), ("hari", "O"), ("sangat", "O"), ("jelas", "O"), ("terlihat", "O")]),

    # === ASPECT sentences ===
    ([("Pemandangannya", "B-ASPECT"), ("sangat", "O"), ("indah", "O"), ("dan", "O"), ("udaranya", "B-ASPECT"), ("sejuk", "O")]),
    ([("Toiletnya", "B-ASPECT"), ("bersih", "O"), ("tapi", "O"), ("antrinya", "O"), ("panjang", "O")]),
    ([("Jalan", "B-ASPECT"), ("menuju", "O"), ("lokasi", "O"), ("rusak", "O"), ("parah", "O"), ("susah", "O"), ("dilalui", "O"), ("motor", "O")]),
    ([("Fasilitas", "B-ASPECT"), ("toilet", "I-ASPECT"), ("dan", "O"), ("mushola", "B-ASPECT"), ("tersedia", "O"), ("cukup", "O"), ("bersih", "O")]),
    ([("Akses", "B-ASPECT"), ("jalannya", "I-ASPECT"), ("lumayan", "O"), ("bagus", "O"), ("sudah", "O"), ("aspal", "O")]),
    ([("Pengelola", "B-ASPECT"), ("sangat", "O"), ("ramah", "O"), ("dan", "O"), ("siap", "O"), ("membantu", "O")]),
    ([("Pemandangan", "B-ASPECT"), ("kabut", "O"), ("pagi", "O"), ("hari", "O"), ("sangat", "O"), ("memukau", "O")]),
    ([("Area", "B-ASPECT"), ("parkir", "I-ASPECT"), ("luas", "O"), ("dan", "O"), ("aman", "O")]),
    ([("Pelayanan", "B-ASPECT"), ("dari", "O"), ("staf", "B-ASPECT"), ("sangat", "O"), ("memuaskan", "O")]),
    ([("Kebersihan", "B-ASPECT"), ("area", "O"), ("camping", "O"), ("kurang", "O"), ("terjaga", "O")]),

    # === Additional varied sentences ===
    ([("Jalur", "O"), ("pendakian", "O"), ("Gunung", "B-LOC"), ("Merbabu", "I-LOC"), ("via", "O"), ("Wekas", "B-LOC"), ("paling", "O"), ("ramai", "O")]),
    ([("Camping", "O"), ("area", "O"), ("Telaga", "B-LOC"), ("Menjer", "I-LOC"), ("sangat", "O"), ("luas", "O"), ("dan", "O"), ("nyaman", "O")]),
    ([("Basecamp", "B-LOC"), ("Kenteng", "I-LOC"), ("Songo", "I-LOC"), ("menyediakan", "O"), ("logistik", "O"), ("lengkap", "O")]),
    ([("Gunung", "B-LOC"), ("Merapi", "I-LOC"), ("jalur", "O"), ("lama", "O"), ("ditutup", "O"), ("setelah", "O"), ("erupsi", "O"), ("tahun", "O"), ("lalu", "O")]),
    ([("Tiket", "O"), ("online", "O"), ("Gunung", "B-LOC"), ("Lawu", "I-LOC"), ("via", "O"), ("Cemoro", "B-LOC"), ("Sewu", "I-LOC"), ("Rp", "B-PRICE"), ("30.000", "I-PRICE")]),
    ([("Fasilitas", "O"), ("air", "O"), ("bersih", "O"), ("di", "O"), ("Pos", "O"), ("2", "O"), ("Gunung", "B-LOC"), ("Prau", "I-LOC"), ("bagus", "O")]),
    ([("Komunitas", "B-ORG"), ("Mapala", "I-ORG"), ("UGM", "I-ORG"), ("rutin", "O"), ("mengadakan", "O"), ("pendakian", "O"), ("ke", "O"), ("Gunung", "B-LOC"), ("Merapi", "I-LOC")]),
    ([("Sewa", "O"), ("trekking", "O"), ("pole", "B-PROD"), ("di", "O"), ("basecamp", "O"), ("Rp", "B-PRICE"), ("10.000", "I-PRICE"), ("per", "I-PRICE"), ("hari", "I-PRICE")]),
    ([("Sabtu", "B-TIME"), ("malam", "I-TIME"), ("ramai", "O"), ("oleh", "O"), ("rombongan", "O"), ("mahasiswa", "O")]),
    ([("Bawa", "O"), ("obat", "O"), ("anti", "O"), ("mabuk", "O"), ("jika", "O"), ("tidak", "O"), ("terbiasa", "O"), ("udara", "O"), ("tipis", "O")]),
]


def sentences_to_tsv(sentences):
    """Konversi list of (token, label) pairs ke format TSV BIO."""
    lines = []
    for sent in sentences:
        for token, label in sent:
            lines.append(f"{token}\t{label}")
        lines.append("")  # baris kosong antar kalimat
    return "\n".join(lines)


if __name__ == "__main__":
    print(f"Total kalimat anotasi manual: {len(MANUAL_SENTENCES)}")

    # Hitung statistik
    all_labels = [label for sent in MANUAL_SENTENCES for _, label in sent]
    label_counts = {}
    for label in all_labels:
        if label != 'O':
            etype = label.split('-')[1] if '-' in label else label
            label_counts[etype] = label_counts.get(etype, 0) + 1

    print("Statistik entitas:")
    for etype, cnt in sorted(label_counts.items()):
        print(f"  {etype}: {cnt} token")

    total_tokens = len(all_labels)
    o_count = all_labels.count('O')
    print(f"  Total token: {total_tokens}")
    print(f"  Token O (outside): {o_count} ({o_count/total_tokens*100:.1f}%)")

    # Simpan TSV
    tsv_content = sentences_to_tsv(MANUAL_SENTENCES)
    OUTPUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_TSV.write_text(tsv_content, encoding='utf-8')
    print(f"\n[OK] Dataset BIO disimpan: {OUTPUT_TSV}")
    print(f"     {len(tsv_content.splitlines())} baris")

    # Update ner_entities.json dengan statistik
    entity_file = ENTITIES_JSON
    if entity_file.exists():
        with open(entity_file, 'r', encoding='utf-8') as f:
            schema = json.load(f)
        schema['statistics']['total_sentences'] = len(MANUAL_SENTENCES)
        schema['statistics']['total_tokens'] = total_tokens
        schema['statistics']['entity_counts'] = label_counts
        with open(entity_file, 'w', encoding='utf-8') as f:
            json.dump(schema, f, ensure_ascii=False, indent=2)
        print(f"[OK] ner_entities.json diupdate dengan statistik")
