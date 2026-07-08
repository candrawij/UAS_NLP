"""
src/utils.py
Utilitas umum untuk manipulasi file dan preprocessing teks sederhana.
"""
import json
import csv
from pathlib import Path

def load_json(path: Path) -> dict:
    """Membaca file JSON dengan encoding UTF-8."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(data: dict, path: Path):
    """Menyimpan file JSON dengan format rapi dan encoding UTF-8."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def clean_text_simple(text: str) -> str:
    """Fungsi pembersih teks dasar untuk membersihkan karakter non-alphanumeric."""
    if not isinstance(text, str):
        return ""
    import re
    text = text.lower()
    text = re.sub(r'https?://\S+|www\.\S+', '', text) # Hapus URL
    text = re.sub(r'[^\w\s]', '', text) # Hapus tanda baca
    return text.strip()
