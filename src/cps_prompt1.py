"""
Modul 2A — CPS Prompt 1: Ekstraksi Aspek
=========================================
Mengambil sampel ulasan dari corpus bersih, mengirim ke LLM,
dan mengidentifikasi aspek-aspek utama domain tempat kemah.

Mode dukungan:
  - Ollama lokal (qwen3:4b, qwen2.5:3b) -- direkomendasikan
  - Cloud LLM (OpenAI / Gemini / Anthropic) via .env
  - Offline (ASPEK_DEFAULT) -- fallback jika tidak ada LLM

Output: data/processed/aspek_final.json
"""

import os
import json
import random
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Import Ollama client (opsional — tidak crash jika tidak ada) ──────────
try:
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).resolve().parent))
    from ollama_client import (
        chat as ollama_chat,
        parse_json_response as ollama_parse,
        is_available as ollama_is_available,
    )
    _OLLAMA_AVAILABLE = True
except ImportError:
    _OLLAMA_AVAILABLE = False

# ── Path ──────────────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).resolve().parent.parent
REVIEWS_PATH  = BASE_DIR / "data" / "processed" / "reviews_clean.csv"
OUTPUT_PATH   = BASE_DIR / "data" / "processed" / "aspek_final.json"

# ── Aspek Default (hasil riset domain kemah Indonesia) ───────────────────
ASPEK_DEFAULT = [
    "suasana",      # ketenangan, kenyamanan atmosfer
    "pemandangan",  # view alam, gunung, bintang, danau
    "akses jalan",  # kemudahan mencapai lokasi
    "fasilitas",    # toilet, air, listrik, warung
    "kebersihan",   # kondisi toilet, area, sampah
    "keamanan",     # keselamatan, penjagaan
    "harga",        # keterjangkauan, value for money
    "kapasitas",    # luas area, kepadatan pengunjung
]

# ── Template Prompt 1 ────────────────────────────────────────────────────
PROMPT_1_SYSTEM = """Kamu adalah analis ulasan wisata alam Indonesia.
Tugasmu HANYA mengidentifikasi aspek penting dari ulasan tempat kemah.
Selalu kembalikan output dalam format JSON yang valid.
Jangan tambahkan penjelasan, komentar, atau teks di luar JSON."""

PROMPT_1_USER = """Berikut adalah kumpulan ulasan dari berbagai tempat kemah di Indonesia:

---
{gabungan_ulasan}
---

Identifikasi KATEGORI ASPEK yang paling sering dibahas (bukan detail spesifik).

Contoh kategori yang BAIK: ["suasana", "pemandangan", "akses jalan", "fasilitas", "kebersihan", "harga"]
Contoh yang BURUK (terlalu spesifik): ["pasir pantai", "harga makanan", "owner ramah", "kamar mandi toilet"]

Kembalikan HANYA JSON berikut (tanpa teks lain):
{{"aspek": ["kategori1", "kategori2", "kategori3"]}}

Aturan:
- Maksimal 10 aspek
- Setiap aspek: 1-2 kata, Bahasa Indonesia, KATEGORI UMUM bukan hal spesifik
- Contoh aspek yang benar: suasana, pemandangan, fasilitas, harga, akses, kebersihan, keamanan"""


# ─────────────────────────────────────────────────────────────────────────
# LLM Clients
# ─────────────────────────────────────────────────────────────────────────

def call_openai(prompt_user: str, prompt_system: str) -> str:
    """Panggil OpenAI API."""
    from openai import OpenAI
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": prompt_system},
            {"role": "user",   "content": prompt_user},
        ],
        temperature=0.3,
        max_tokens=500,
    )
    return response.choices[0].message.content.strip()


def call_gemini(prompt_user: str, prompt_system: str) -> str:
    """Panggil Google Gemini API."""
    import google.generativeai as genai
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel(
        model_name=os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
        system_instruction=prompt_system,
    )
    response = model.generate_content(
        prompt_user,
        generation_config={"temperature": 0.3, "max_output_tokens": 500},
    )
    return response.text.strip()


def call_anthropic(prompt_user: str, prompt_system: str) -> str:
    """Panggil Anthropic Claude API."""
    import anthropic
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    message = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-3-haiku-20240307"),
        max_tokens=500,
        system=prompt_system,
        messages=[{"role": "user", "content": prompt_user}],
    )
    return message.content[0].text.strip()


def call_ollama(prompt_user: str, prompt_system: str, model: str = "qwen3:4b") -> str:
    """Panggil Ollama LLM lokal."""
    if not _OLLAMA_AVAILABLE:
        raise RuntimeError("ollama_client.py tidak ditemukan di src/")
    raw = ollama_chat(prompt_user, model=model, system=prompt_system)
    if raw is None:
        raise RuntimeError(f"Ollama tidak merespons untuk model {model}")
    return raw


def call_llm(prompt_user: str, prompt_system: str, model: str = "qwen3:4b") -> str:
    """
    Auto-detect provider:
    1. Ollama lokal (jika aktif dan model tersedia) -- prioritas
    2. OpenAI (jika OPENAI_API_KEY tersedia)
    3. Gemini (jika GEMINI_API_KEY tersedia)
    4. Anthropic (jika ANTHROPIC_API_KEY tersedia)
    """
    if _OLLAMA_AVAILABLE and ollama_is_available(model):
        return call_ollama(prompt_user, prompt_system, model)
    elif os.getenv("OPENAI_API_KEY"):
        return call_openai(prompt_user, prompt_system)
    elif os.getenv("GEMINI_API_KEY"):
        return call_gemini(prompt_user, prompt_system)
    elif os.getenv("ANTHROPIC_API_KEY"):
        return call_anthropic(prompt_user, prompt_system)
    else:
        raise EnvironmentError(
            "Tidak ada LLM yang tersedia. Pilihan:\n"
            "  1. Jalankan: ollama serve (pastikan qwen3:4b atau qwen2.5:3b sudah di-pull)\n"
            "  2. Set OPENAI_API_KEY, GEMINI_API_KEY, atau ANTHROPIC_API_KEY di .env"
        )


def parse_llm_json(raw: str) -> list:
    """Parse JSON output dari LLM, robust terhadap markdown fences."""
    # Hapus markdown code block jika ada
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"```[a-z]*\n?", "", raw)
        raw = raw.replace("```", "").strip()
    # Cari JSON object
    import re
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        data = json.loads(match.group())
        return data.get("aspek", [])
    return []


# ─────────────────────────────────────────────────────────────────────────
# Seleksi & Filter Aspek
# ─────────────────────────────────────────────────────────────────────────

ASPEK_TERLALU_UMUM = {
    "tempat", "bagus", "baik", "pengalaman", "wisata", "alam",
    "camping", "kemah", "berkemah", "camp", "lokasi", "tempat kemah",
}


def filter_aspek(aspek_list: list) -> list:
    """
    Filter aspek dari LLM:
    - Hapus aspek yang terlalu umum
    - Hapus aspek yang terlalu panjang (> 4 kata) — terlalu literal
    - Hapus duplikat (case-insensitive)
    - Normalisasi ke huruf kecil
    """
    seen   = set()
    result = []
    for aspek in aspek_list:
        if not isinstance(aspek, str):
            continue
        aspek_lower = aspek.lower().strip()
        # Tolak terlalu panjang (> 4 kata — kemungkinan mengutip kalimat)
        if len(aspek_lower.split()) > 4:
            continue
        # Tolak terlalu umum
        if aspek_lower in ASPEK_TERLALU_UMUM:
            continue
        # Tolak duplikat
        if aspek_lower not in seen:
            seen.add(aspek_lower)
            result.append(aspek_lower)
    return result


# ─────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────

def run_cps_prompt1(
    reviews_path:  Path = REVIEWS_PATH,
    output_path:   Path = OUTPUT_PATH,
    n_samples:     int  = 200,
    use_llm:       bool = True,
    model:         str  = "qwen3:4b",
    verbose:       bool = True,
) -> list:
    """
    Jalankan CPS Prompt 1: ekstraksi aspek dari sampel ulasan.

    Args:
        reviews_path: Path ke reviews_clean.csv
        output_path:  Path output aspek_final.json
        n_samples:    Jumlah sampel ulasan yang dikirim ke LLM
        use_llm:      Jika False, langsung gunakan ASPEK_DEFAULT
        verbose:      Print progress

    Returns:
        List aspek final
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # ── Jika tidak pakai LLM, gunakan default ────────────────────────────
    if not use_llm:
        if verbose:
            print("[Prompt 1] Mode offline: menggunakan ASPEK_DEFAULT")
        aspek_final = ASPEK_DEFAULT.copy()
        _save_aspek(aspek_final, output_path, verbose)
        return aspek_final

    # ── Load reviews ──────────────────────────────────────────────────────
    if verbose:
        print(f"[Prompt 1] Loading reviews dari {reviews_path} ...")
    df = pd.read_csv(reviews_path, encoding='utf-8')

    # Sampel acak, distribusikan merata ke semua tempat
    places = df['Nama_Tempat'].unique().tolist()
    n_per_place = max(1, n_samples // len(places))
    sampled = (
        df.groupby('Nama_Tempat')
        .apply(lambda g: g.sample(min(n_per_place, len(g)), random_state=42))
        .reset_index(drop=True)
    )
    if len(sampled) < n_samples:
        # Tambah sisa secara acak
        extra = df.sample(min(n_samples - len(sampled), len(df)), random_state=42)
        sampled = pd.concat([sampled, extra]).drop_duplicates('Doc_ID')

    sampled = sampled.head(n_samples)
    if verbose:
        print(f"      Sampel: {len(sampled)} ulasan dari {sampled['Nama_Tempat'].nunique()} tempat")

    # Gabungkan ulasan menjadi satu blok teks
    ulasan_list = sampled['Teks_Bersih'].tolist()
    gabungan = "\n\n".join(
        f"[{i+1}] {teks}" for i, teks in enumerate(ulasan_list) if isinstance(teks, str)
    )

    # ── Kirim ke LLM ──────────────────────────────────────────────────────
    if verbose:
        provider = "Ollama" if (_OLLAMA_AVAILABLE and ollama_is_available(model)) else "Cloud API"
        print(f"[Prompt 1] Mengirim sampel ke LLM ({provider}, model: {model}) ...")
    try:
        import re  # noqa
        prompt_user  = PROMPT_1_USER.format(gabungan_ulasan=gabungan)
        raw_response = call_llm(prompt_user, PROMPT_1_SYSTEM, model=model)
        if verbose:
            print(f"      LLM Response (first 400 chars):\n{raw_response[:400]}\n")

        # Coba ollama_parse dulu (lebih robust untuk Qwen3), fallback ke parse_llm_json
        parsed = None
        if _OLLAMA_AVAILABLE:
            parsed = ollama_parse(raw_response)
            if parsed and isinstance(parsed.get("aspek"), list):
                aspek_llm = [str(a).lower().strip() for a in parsed["aspek"] if a]
            else:
                aspek_llm = parse_llm_json(raw_response)
        else:
            aspek_llm = parse_llm_json(raw_response)

        aspek_filtered = filter_aspek(aspek_llm)

        if len(aspek_filtered) < 4:
            if verbose:
                print("[WARNING] Aspek LLM terlalu sedikit, fallback ke ASPEK_DEFAULT")
            aspek_final = ASPEK_DEFAULT.copy()
        else:
            # Gabungkan: aspek LLM + pastikan aspek penting ada
            aspek_final = aspek_filtered[:10]
            for default_a in ASPEK_DEFAULT:
                if default_a not in aspek_final and len(aspek_final) < 10:
                    aspek_final.append(default_a)

        if verbose:
            print(f"      Aspek dari LLM ({len(aspek_llm)}): {aspek_llm}")
            print(f"      Aspek final ({len(aspek_final)}): {aspek_final}")

    except Exception as e:
        print(f"[ERROR] LLM gagal: {e}")
        print("        Fallback ke ASPEK_DEFAULT")
        aspek_final = ASPEK_DEFAULT.copy()

    _save_aspek(aspek_final, output_path, verbose, model=model)
    return aspek_final


def _save_aspek(aspek_list: list, output_path: Path, verbose: bool,
                model: str = "offline") -> None:
    """Simpan aspek final ke JSON."""
    data = {
        "aspek":  aspek_list,
        "source": "llm" if model != "offline" else "default",
        "model":  model,
        "keterangan": {
            "suasana":     "ketenangan, kenyamanan atmosfer",
            "pemandangan": "view alam, gunung, bintang, danau",
            "akses jalan": "kemudahan mencapai lokasi",
            "fasilitas":   "toilet, air, listrik, warung",
            "kebersihan":  "kondisi toilet, area, sampah",
            "keamanan":    "keselamatan, penjagaan",
            "harga":       "keterjangkauan, value for money",
            "kapasitas":   "luas area, kepadatan pengunjung",
        }
    }
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    if verbose:
        print(f"\n[OK] Aspek final disimpan ke: {output_path}")
        print(f"   Aspek: {aspek_list}")


# ─────────────────────────────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description="CPS Prompt 1 -- Ekstraksi Aspek")
    parser.add_argument('--no-llm', action='store_true',
                        help="Gunakan aspek default tanpa memanggil LLM")
    parser.add_argument('--model', default='qwen3:4b',
                        choices=['qwen3:4b', 'qwen2.5:3b'],
                        help="Model Ollama (default: qwen3:4b)")
    parser.add_argument('--samples', type=int, default=200,
                        help="Jumlah sampel ulasan (default: 200)")
    args = parser.parse_args()

    run_cps_prompt1(use_llm=not args.no_llm, model=args.model, n_samples=args.samples)
