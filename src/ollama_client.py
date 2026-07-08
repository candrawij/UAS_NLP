"""
src/ollama_client.py
====================
Wrapper untuk Ollama API — digunakan oleh cps_prompt1.py dan cps_prompt2.py.
Mendukung retry otomatis, parsing JSON robust, dan penghapusan <think> tags Qwen3.
"""

import json
import re
import time
import requests
from typing import Optional

# ── Konfigurasi default ───────────────────────────────────────────────────────
OLLAMA_HOST   = "http://localhost:11434"
# qwen2.5:3b lebih andal di CPU (tidak memiliki thinking mode yang bermasalah)
# qwen3:4b lebih kapabel tapi butuh GPU atau RAM lebih besar untuk thinking mode
DEFAULT_MODEL = "qwen2.5:3b"

GENERATION_CONFIG = {
    "temperature": 0.0,     # deterministik — penting untuk konsistensi JSON
    "top_p":       1.0,
    "num_predict": 1024,    # cukup untuk output JSON
}

# /no_think untuk qwen3 jika dipakai (tidak selalu efektif di semua CPU setup)
QWEN3_EXTRA_OPTIONS = {}  # reserved


# ── Fungsi utama: chat ────────────────────────────────────────────────────────

def chat(
    prompt:      str,
    model:       str   = DEFAULT_MODEL,
    system:      str   = "",
    max_retries: int   = 3,
    retry_delay: float = 2.0,
) -> Optional[str]:
    """
    Kirim prompt ke Ollama dan kembalikan teks respons.
    Melakukan retry otomatis jika terjadi timeout atau error.

    Returns:
        str  : teks respons dari model (sudah di-strip)
        None : jika semua retry gagal
    """
    # Tentukan options
    options = dict(GENERATION_CONFIG)

    messages = []
    if system:
        # Untuk qwen3: coba tambahkan /no_think (tidak selalu efektif di semua setup)
        # qwen2.5:3b tidak butuh ini karena tidak memiliki thinking mode
        if "qwen3" in model.lower() and "/no_think" not in system:
            system = system + " /no_think"
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model":   model,
        "messages": messages,
        "stream":  False,
        "options": options,
    }

    for attempt in range(1, max_retries + 1):
        try:
            response = requests.post(
                f"{OLLAMA_HOST}/api/chat",
                json=payload,
                timeout=90,     # Qwen 4b bisa lambat di CPU
            )
            response.raise_for_status()
            result = response.json()
            return result["message"]["content"].strip()

        except requests.exceptions.Timeout:
            print(f"  [Ollama] Timeout (attempt {attempt}/{max_retries})")
        except requests.exceptions.ConnectionError:
            print(f"  [Ollama] Koneksi gagal. Pastikan 'ollama serve' aktif.")
            return None
        except Exception as e:
            print(f"  [Ollama] Error attempt {attempt}: {e}")

        if attempt < max_retries:
            time.sleep(retry_delay)

    return None


# ── Parsing JSON robust ───────────────────────────────────────────────────────

def parse_json_response(raw: str) -> Optional[dict]:
    """
    Parse JSON dari respons LLM secara robust.
    Menangani:
      - <think>...</think> tags dari Qwen3
      - Teks penjelas sebelum/sesudah JSON
      - JSON object { } dan array [ ]
    """
    if raw is None:
        return None

    # Hapus blok <think>...</think> dari Qwen3
    if "<think>" in raw and "</think>" in raw:
        start = raw.find("</think>")
        raw   = raw[start + len("</think>"):].strip()

    # Coba parse langsung
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # Cari blok JSON object {...}
    matches = re.findall(r'\{[^{}]*\}', raw, re.DOTALL)
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue

    # Cari blok JSON array [...]
    matches = re.findall(r'\[[^\[\]]*\]', raw, re.DOTALL)
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue

    return None


# ── Cek ketersediaan model ────────────────────────────────────────────────────

def is_available(model: str = DEFAULT_MODEL) -> bool:
    """
    Cek apakah Ollama aktif dan model yang diminta tersedia.
    Mendukung pencocokan nama model dengan atau tanpa tag version.
    """
    try:
        r = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        r.raise_for_status()
        models = [m["name"] for m in r.json().get("models", [])]
        # Cek exact match atau prefix match (qwen3:4b == qwen3:4b)
        return model in models or any(m.startswith(model.split(":")[0]) for m in models)
    except Exception:
        return False


def list_models() -> list:
    """Kembalikan daftar model yang tersedia di Ollama."""
    try:
        r = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        r.raise_for_status()
        return [m["name"] for m in r.json().get("models", [])]
    except Exception:
        return []


# ── CLI utility ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Mengecek koneksi Ollama...")
    models = list_models()
    if models:
        print(f"  Ollama aktif. Model tersedia: {models}")
        # Test singkat
        print(f"\nTest chat dengan {DEFAULT_MODEL}...")
        resp = chat(
            'Balas hanya dengan JSON ini: {"status": "ok", "model": "test"}',
            model=DEFAULT_MODEL,
            system="Kamu hanya membalas dengan JSON yang valid.",
        )
        print(f"  Respons: {resp}")
        parsed = parse_json_response(resp)
        print(f"  Parsed : {parsed}")
    else:
        print("  Ollama tidak aktif atau tidak ada model yang tersedia.")
        print("  Jalankan: ollama serve")
