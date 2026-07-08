"""
Modul 2B — CPS Prompt 2: Aspect-Aware Review Tagging
======================================================
Untuk setiap ulasan, tentukan aspek yang dibahas + sentimen.

Mode dukungan:
  - Ollama lokal (qwen3:4b, qwen2.5:3b) — direkomendasikan
  - Cloud LLM (OpenAI / Gemini / Anthropic) via .env
  - Rule-based (keyword matching) — fallback offline

Fitur utama:
  - Few-shot examples untuk meningkatkan konsistensi output Qwen3
  - Caching per Doc_ID (resume otomatis jika proses terputus)
  - Simpan cache setiap 50 ulasan
  - Validasi & filter output: hanya aspek dari aspek_list yang disimpan

Output: data/processed/reviews_tagged.csv
Cache : data/processed/tagging_cache_llm.json (LLM)
        data/processed/tagging_cache.json     (rule-based)
"""

import os
import re
import json
import time
import pandas as pd
from pathlib import Path
from tqdm import tqdm
from dotenv import load_dotenv

load_dotenv()

# ── Import Ollama client ───────────────────────────────────────────────────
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

# ── Path ───────────────────────────────────────────────────────────────────
BASE_DIR         = Path(__file__).resolve().parent.parent
REVIEWS_PATH     = BASE_DIR / "data" / "processed" / "reviews_clean.csv"
ASPEK_PATH       = BASE_DIR / "data" / "processed" / "aspek_final.json"
OUTPUT_PATH      = BASE_DIR / "data" / "processed" / "reviews_tagged.csv"
CACHE_PATH_RB    = BASE_DIR / "data" / "processed" / "tagging_cache.json"
CACHE_PATH_LLM   = BASE_DIR / "data" / "processed" / "tagging_cache_llm.json"

# ── System Prompt Prompt 2 ────────────────────────────────────────────────
SYSTEM_PROMPT_2 = """Kamu adalah analis ulasan tempat wisata alam Indonesia.
Tugasmu mengidentifikasi aspek yang dibahas dalam sebuah ulasan.
Selalu kembalikan output JSON yang valid saja, tanpa teks tambahan."""

# ── User Prompt Template ──────────────────────────────────────────────────
USER_PROMPT_2 = """Daftar aspek valid: {aspek_list}

Ulasan tempat kemah:
"{teks}"

Tentukan:
1. Aspek mana dari daftar di atas yang BENAR-BENAR dibahas atau diimplikasikan
2. Sentimen keseluruhan ulasan

Kembalikan HANYA JSON ini (tanpa teks lain):
{{"aspek_relevan": ["aspek1", "aspek2"], "sentimen": "positif"}}

Aturan sentimen:
- "positif" -> ulasan memuji atau puas
- "negatif" -> ulasan mengkritik atau kecewa
- "netral"  -> ulasan deskriptif tanpa emosi jelas

Jika tidak ada aspek yang relevan:
{{"aspek_relevan": [], "sentimen": "netral"}}"""

# ── Few-Shot Examples (meningkatkan konsistensi Qwen3) ────────────────────
FEW_SHOT_EXAMPLES = [
    {
        "teks": "Pemandangannya bagus banget, sejuk dan tenang. Toilet ada, akses jalan lumayan tapi worth it",
        "output": {"aspek_relevan": ["pemandangan", "suasana", "fasilitas", "akses jalan"], "sentimen": "positif"}
    },
    {
        "teks": "Fasilitasnya sangat tidak layak. WC kotor, keran mati, tidak ada air. Harga tiket 50k 2 orang",
        "output": {"aspek_relevan": ["fasilitas", "kebersihan", "harga"], "sentimen": "negatif"}
    },
    {
        "teks": "Tempatnya luas banget, cocok buat rombongan. Tapi agak sepi, kurang ramai pengunjungnya.",
        "output": {"aspek_relevan": ["kapasitas"], "sentimen": "netral"}
    },
    {
        "teks": "Sunrise-nya cantik banget! View gunung dari atas sini bikin merinding. Milky way juga kelihatan.",
        "output": {"aspek_relevan": ["pemandangan"], "sentimen": "positif"}
    },
    {
        "teks": "Harga tiket murah, tapi jalan menuju kesini sangat rusak dan berbatu, susah banget dilalui motor.",
        "output": {"aspek_relevan": ["harga", "akses jalan"], "sentimen": "negatif"}
    },
]


def _build_few_shot_system(aspek_list: list) -> str:
    """Gabungkan SYSTEM_PROMPT_2 + contoh few-shot menjadi satu system prompt."""
    contoh_str = "\n\n".join([
        f'Contoh {i+1}:\nUlasan: "{ex["teks"]}"\nOutput: {json.dumps(ex["output"], ensure_ascii=False)}'
        for i, ex in enumerate(FEW_SHOT_EXAMPLES)
    ])
    return (
        f"{SYSTEM_PROMPT_2}\n\n"
        f"Aspek yang valid: {aspek_list}\n\n"
        f"Berikut contoh format jawaban yang benar:\n\n{contoh_str}\n\n"
        f"Selalu ikuti format JSON di atas. Jangan tambahkan penjelasan apapun."
    )


# ─────────────────────────────────────────────────────────────────────────
# Rule-based Fallback
# ─────────────────────────────────────────────────────────────────────────

KEYWORD_MAP = {
    "suasana": [
        "suasana", "atmosfer", "tenang", "nyaman", "asri", "sejuk", "dingin",
        "segar", "syahdu", "damai", "sunyi", "sepi", "ketenangan",
        "betah", "rileks", "healing", "slow living", "santai",
    ],
    "pemandangan": [
        "pemandangan", "view", "indah", "cantik", "gunung", "bukit",
        "danau", "telaga", "waduk", "sunrise", "sunset", "bintang",
        "milky way", "alam", "landscape", "panorama", "kabut", "hijau",
        "puncak", "kawah", "samudera", "laut", "pantai",
    ],
    "akses jalan": [
        "jalan", "akses", "jalur", "medan", "tanjakan", "turunan", "licin",
        "rusak", "aspal", "berbatu", "menantang", "ekstrim",
        "sulit", "mudah", "sampai", "menuju", "kendaraan", "motor", "mobil",
    ],
    "fasilitas": [
        "fasilitas", "toilet", "wc", "kamar mandi", "air", "listrik",
        "warung", "mushola", "masjid", "parkir", "tenda", "perlengkapan",
        "kompor", "stop kontak", "wifi", "sinyal", "shelter", "gazebo",
    ],
    "kebersihan": [
        "bersih", "kotor", "sampah", "kebersihan", "kumuh", "terawat",
        "jorok", "bau", "menjaga kebersihan",
    ],
    "keamanan": [
        "aman", "keamanan", "bahaya", "berbahaya", "penjagaan", "petugas",
        "resiko", "selamat", "waspada",
    ],
    "harga": [
        "harga", "tiket", "biaya", "mahal", "murah", "terjangkau",
        "worth", "worth it", "bayar", "tarif", "gratis", "retribusi",
        "ekonomis", "hemat",
    ],
    "kapasitas": [
        "luas", "sempit", "kapasitas", "penuh", "padat",
        "area", "lahan", "slot", "rombongan", "komunitas", "group",
    ],
}

POSITIVE_WORDS = {
    "bagus", "indah", "cantik", "keren", "mantap", "recommended",
    "rekomendasi", "worth", "memuaskan", "menyenangkan", "oke", "asik",
    "nyaman", "bersih", "aman", "murah", "terjangkau", "luar biasa",
    "amazing", "best", "good", "great", "suka", "betah",
}
NEGATIVE_WORDS = {
    "buruk", "jelek", "kotor", "mahal", "berbahaya", "rusak", "kurang",
    "kecewa", "sangat disayangkan", "tidak layak", "licin",
    "sulit", "susah", "menyusahkan", "tidak rekomendasi",
}


def rule_based_tag(teks: str, aspek_list: list) -> dict:
    """Rule-based tagging via keyword matching. Digunakan sebagai fallback."""
    if not isinstance(teks, str) or not teks.strip():
        return {"aspek_relevan": [], "sentimen": "netral"}

    teks_lower = teks.lower()
    aspek_relevan = []
    for aspek in aspek_list:
        keywords = KEYWORD_MAP.get(aspek, [])
        if any(kw in teks_lower for kw in keywords):
            aspek_relevan.append(aspek)

    pos_count = sum(1 for w in POSITIVE_WORDS if w in teks_lower)
    neg_count = sum(1 for w in NEGATIVE_WORDS if w in teks_lower)

    if pos_count > neg_count:
        sentimen = "positif"
    elif neg_count > pos_count:
        sentimen = "negatif"
    else:
        sentimen = "netral"

    return {"aspek_relevan": aspek_relevan, "sentimen": sentimen}


# ─────────────────────────────────────────────────────────────────────────
# LLM Tagging (Ollama / Cloud)
# ─────────────────────────────────────────────────────────────────────────

def _validate_tag(parsed: dict, aspek_list: list) -> dict:
    """Validasi dan normalisasi output LLM."""
    if not parsed or not isinstance(parsed, dict):
        return {"aspek_relevan": [], "sentimen": "netral"}
    aspek_relevan = [
        a for a in parsed.get("aspek_relevan", [])
        if isinstance(a, str) and a in aspek_list
    ]
    sentimen = str(parsed.get("sentimen", "netral")).lower()
    if sentimen not in ("positif", "negatif", "netral"):
        sentimen = "netral"
    return {"aspek_relevan": aspek_relevan, "sentimen": sentimen}


def tag_with_ollama(
    teks:        str,
    aspek_list:  list,
    model:       str  = "qwen3:4b",
    few_shot:    bool = True,
    system_cache: str = None,  # pre-built few-shot system prompt
) -> dict:
    """Tag satu ulasan menggunakan Ollama (qwen3:4b atau qwen2.5:3b)."""
    if few_shot and system_cache:
        system = system_cache
        prompt = f'Ulasan: "{teks[:800]}"\nOutput JSON:'
    else:
        system = SYSTEM_PROMPT_2
        prompt = USER_PROMPT_2.format(
            aspek_list=aspek_list,
            teks=teks[:800],
        )

    raw    = ollama_chat(prompt, model=model, system=system)
    parsed = ollama_parse(raw)
    return _validate_tag(parsed, aspek_list)


def tag_with_cloud_llm(teks: str, aspek_list: list) -> dict:
    """Tag satu ulasan via Cloud LLM (OpenAI / Gemini / Anthropic)."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from cps_prompt1 import call_llm  # reuse existing cloud router

    prompt = USER_PROMPT_2.format(aspek_list=aspek_list, teks=teks[:800])
    raw    = call_llm(prompt, SYSTEM_PROMPT_2, model="")

    # Robust parse
    parsed = None
    if _OLLAMA_AVAILABLE:
        parsed = ollama_parse(raw)
    if not parsed:
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group())
            except Exception:
                pass
    return _validate_tag(parsed, aspek_list)


# ─────────────────────────────────────────────────────────────────────────
# Cache Management
# ─────────────────────────────────────────────────────────────────────────

def load_cache(cache_path: Path) -> dict:
    if cache_path.exists():
        with open(cache_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_cache(cache: dict, cache_path: Path) -> None:
    with open(cache_path, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False)


# ─────────────────────────────────────────────────────────────────────────
# run_rule_based — mode offline, untuk backward compat
# ─────────────────────────────────────────────────────────────────────────

def run_rule_based(
    reviews_path: Path = REVIEWS_PATH,
    aspek_path:   Path = ASPEK_PATH,
    output_path:  Path = OUTPUT_PATH,
    cache_path:   Path = CACHE_PATH_RB,
    verbose:      bool = True,
) -> pd.DataFrame:
    """Jalankan tagging rule-based (mode offline, cepat)."""
    return run_cps_prompt2(
        reviews_path=reviews_path,
        aspek_path=aspek_path,
        output_path=output_path,
        cache_path=cache_path,
        use_llm=False,
        model="",
        verbose=verbose,
    )


# ─────────────────────────────────────────────────────────────────────────
# run_with_llm — mode LLM via Ollama
# ─────────────────────────────────────────────────────────────────────────

def run_with_llm(
    reviews_path: Path  = REVIEWS_PATH,
    aspek_path:   Path  = ASPEK_PATH,
    output_path:  Path  = OUTPUT_PATH,
    cache_path:   Path  = CACHE_PATH_LLM,
    model:        str   = "qwen3:4b",
    few_shot:     bool  = True,
    save_every:   int   = 50,
    verbose:      bool  = True,
) -> pd.DataFrame:
    """Jalankan tagging LLM via Ollama (qwen3:4b direkomendasikan)."""
    return run_cps_prompt2(
        reviews_path=reviews_path,
        aspek_path=aspek_path,
        output_path=output_path,
        cache_path=cache_path,
        use_llm=True,
        model=model,
        few_shot=few_shot,
        batch_size=save_every,
        verbose=verbose,
    )


# ─────────────────────────────────────────────────────────────────────────
# Main Entry Point
# ─────────────────────────────────────────────────────────────────────────

def run_cps_prompt2(
    reviews_path: Path  = REVIEWS_PATH,
    aspek_path:   Path  = ASPEK_PATH,
    output_path:  Path  = OUTPUT_PATH,
    cache_path:   Path  = CACHE_PATH_RB,
    use_llm:      bool  = False,
    model:        str   = "qwen3:4b",
    few_shot:     bool  = True,
    batch_size:   int   = 50,
    delay_sec:    float = 0.0,
    verbose:      bool  = True,
) -> pd.DataFrame:
    """
    Jalankan CPS Prompt 2: tagging aspek dan sentimen per ulasan.

    Args:
        use_llm   : True = gunakan LLM (Ollama/cloud), False = rule-based
        model     : nama model Ollama (qwen3:4b / qwen2.5:3b)
        few_shot  : gunakan few-shot examples (hanya berlaku untuk LLM)
        batch_size: simpan cache setiap N ulasan baru
        delay_sec : delay antar request (rate limiting, default 0 untuk lokal)
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # ── Load aspek ─────────────────────────────────────────────────────────
    with open(aspek_path, 'r', encoding='utf-8') as f:
        aspek_data = json.load(f)
    aspek_list = aspek_data["aspek"]

    # ── Load reviews ───────────────────────────────────────────────────────
    df = pd.read_csv(reviews_path, encoding='utf-8')

    if verbose:
        print(f"[Prompt 2] Aspek: {aspek_list}")
        print(f"[Prompt 2] Total ulasan: {len(df):,}")

    # ── Tentukan mode & validasi ──────────────────────────────────────────
    if use_llm:
        use_ollama = _OLLAMA_AVAILABLE and bool(model) and ollama_is_available(model)
        if use_ollama:
            mode_str = f"LLM-Ollama ({model})"
            if verbose:
                print(f"[Prompt 2] Mode: {mode_str}")
            # Pre-build few-shot system prompt sekali saja (hemat token)
            system_cache = _build_few_shot_system(aspek_list) if few_shot else None
        else:
            # Fallback ke cloud LLM jika Ollama tidak tersedia
            mode_str = "LLM-Cloud"
            system_cache = None
            if verbose:
                print(f"[Prompt 2] Ollama tidak tersedia. Mencoba Cloud LLM...")
    else:
        mode_str     = "Rule-based"
        use_ollama   = False
        system_cache = None
        if verbose:
            print(f"[Prompt 2] Mode: {mode_str}")

    # ── Load cache ────────────────────────────────────────────────────────
    cache = load_cache(cache_path)
    if verbose and cache:
        print(f"[Prompt 2] Cache: {len(cache):,} ulasan sudah diproses (resume)")

    # ── Proses ulasan ──────────────────────────────────────────────────────
    results_aspek    = []
    results_sentimen = []
    new_processed    = 0

    for _, row in tqdm(df.iterrows(), total=len(df),
                       desc="Tagging ulasan", disable=not verbose):
        doc_id = str(row["Doc_ID"])
        teks   = str(row.get("Teks_Bersih", ""))
        rating = float(row.get("Rating_Teks", 3.0)) if pd.notna(row.get("Rating_Teks")) else 3.0

        # ── Cache hit ────────────────────────────────────────────────────
        if doc_id in cache:
            cached = cache[doc_id]
            results_aspek.append(json.dumps(cached["aspek_relevan"], ensure_ascii=False))
            results_sentimen.append(cached["sentimen"])
            continue

        # ── Tag baru ─────────────────────────────────────────────────────
        tag = None

        if use_llm:
            try:
                if use_ollama:
                    tag = tag_with_ollama(
                        teks, aspek_list, model=model,
                        few_shot=few_shot, system_cache=system_cache,
                    )
                else:
                    tag = tag_with_cloud_llm(teks, aspek_list)
                if delay_sec > 0:
                    time.sleep(delay_sec)
            except Exception as e:
                if verbose:
                    print(f"\n[WARN] LLM error Doc_ID={doc_id}: {e} → rule-based fallback")
                tag = None

        if tag is None:
            tag = rule_based_tag(teks, aspek_list)
            # Override sentimen dari rating jika netral & tidak ada aspek
            if not tag["aspek_relevan"] or tag["sentimen"] == "netral":
                tag["sentimen"] = _rating_to_sentimen(rating)

        # Simpan ke cache
        cache[doc_id] = tag
        new_processed += 1

        results_aspek.append(json.dumps(tag["aspek_relevan"], ensure_ascii=False))
        results_sentimen.append(tag["sentimen"])

        # Simpan cache berkala
        if new_processed % batch_size == 0:
            save_cache(cache, cache_path)

    # Simpan cache final
    save_cache(cache, cache_path)

    # ── Gabungkan ke DataFrame ────────────────────────────────────────────
    df["Aspek_Relevan"] = results_aspek
    df["Sentimen"]      = results_sentimen
    df.to_csv(output_path, index=False, encoding="utf-8")

    if verbose:
        cached_count = len(df) - new_processed
        print(f"\n[OK] Selesai! Output disimpan ke: {output_path}")
        print(f"   Total ulasan ditagging : {len(df):,}")
        if use_llm:
            print(f"   Diproses oleh LLM     : {new_processed:,}")
            print(f"   Dari cache            : {cached_count:,}")
        _print_stats(df, aspek_list)

    return df


# ─────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────

def _rating_to_sentimen(rating: float) -> str:
    if rating >= 4.0:
        return "positif"
    elif rating <= 2.0:
        return "negatif"
    return "netral"


def _print_stats(df: pd.DataFrame, aspek_list: list) -> None:
    print("\nDistribusi Sentimen:")
    print(df["Sentimen"].value_counts().to_string())

    aspek_count = {a: 0 for a in aspek_list}
    for row_aspek in df["Aspek_Relevan"]:
        try:
            for a in json.loads(row_aspek):
                if a in aspek_count:
                    aspek_count[a] += 1
        except Exception:
            pass

    total = len(df)
    print("\nFrekuensi Aspek Terdeteksi:")
    for a, c in sorted(aspek_count.items(), key=lambda x: -x[1]):
        print(f"   {a:<15}: {c:,} ({c/total*100:.1f}%)")


# ─────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="CPS Prompt 2 -- Tagging Aspek")
    parser.add_argument("--llm", action="store_true",
                        help="Gunakan LLM (default: rule-based)")
    parser.add_argument("--model", default="qwen3:4b",
                        choices=["qwen3:4b", "qwen2.5:3b"],
                        help="Model Ollama (default: qwen3:4b)")
    parser.add_argument("--no-few-shot", action="store_true",
                        help="Nonaktifkan few-shot examples")
    parser.add_argument("--batch", type=int, default=50,
                        help="Simpan cache setiap N ulasan baru (default: 50)")
    args = parser.parse_args()

    run_cps_prompt2(
        use_llm=args.llm,
        model=args.model,
        few_shot=not args.no_few_shot,
        batch_size=args.batch,
    )
