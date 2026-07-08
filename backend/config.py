"""
backend/config.py
Membaca .env dan mengekspos semua konfigurasi sebagai konstanta.
Satu-satunya file yang tahu tentang lokasi project SAGCN.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env dari root project E:\Web Kemah\
# (dua level di atas backend/config.py: backend/ -> E:\Web Kemah\)
ENV_FILE = Path(__file__).parent.parent / ".env"
load_dotenv(ENV_FILE)

# ── Path ke project SAGCN ─────────────────────────────────────────────────────
_SAGCN_ROOT = os.getenv("SAGCN_ROOT")

if not _SAGCN_ROOT:
    raise EnvironmentError(
        "SAGCN_ROOT tidak ditemukan di .env\n"
        f"Pastikan file .env ada di: {ENV_FILE.parent}\n"
        "Dan berisi: SAGCN_ROOT=E:/NLP1"
    )

SAGCN_ROOT = Path(_SAGCN_ROOT)

# Validasi folder SAGCN benar-benar ada
if not SAGCN_ROOT.exists():
    raise FileNotFoundError(
        f"Folder SAGCN tidak ditemukan: {SAGCN_ROOT}\n"
        "Periksa nilai SAGCN_ROOT di file .env"
    )

# ── Path file data (dari SAGCN) ───────────────────────────────────────────────
FAISS_INDEX_PATH = SAGCN_ROOT / "data" / "embeddings" / "index.faiss"
METADATA_PATH    = SAGCN_ROOT / "data" / "embeddings" / "metadata.json"
PROFILES_PATH    = SAGCN_ROOT / "data" / "processed"  / "place_profiles.json"
ABSA_MODEL_PATH  = SAGCN_ROOT / "data" / "processed"  / "absa_pipeline.joblib"

# Validasi file-file penting ada
_required_files = {
    "FAISS index":    FAISS_INDEX_PATH,
    "Metadata":       METADATA_PATH,
    "Place profiles": PROFILES_PATH,
    "ABSA model":     ABSA_MODEL_PATH,
}

for name, path in _required_files.items():
    if not path.exists():
        raise FileNotFoundError(
            f"{name} tidak ditemukan: {path}\n"
            "Pastikan pipeline SAGCN sudah dijalankan (step: embed)"
        )

# ── Konfigurasi backend ───────────────────────────────────────────────────────
BACKEND_PORT    = int(os.getenv("BACKEND_PORT", "8000"))
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
ADMIN_PASSWORD  = os.getenv("ADMIN_PASSWORD", "admin123")

# ── Parameter retrieval ───────────────────────────────────────────────────────
DEFAULT_K    = int(os.getenv("DEFAULT_K", "10"))
MAX_K        = 20
RERANK_ALPHA = float(os.getenv("RERANK_ALPHA", "0.7"))
RERANK_BETA  = float(os.getenv("RERANK_BETA",  "0.2"))
RERANK_GAMMA = float(os.getenv("RERANK_GAMMA", "0.1"))

# ── Model embedding ───────────────────────────────────────────────────────────
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "paraphrase-multilingual-MiniLM-L12-v2"
)


def print_config():
    """Cetak konfigurasi saat startup untuk debugging."""
    print("=" * 60)
    print("  Camping Website — Backend Config")
    print("=" * 60)
    print(f"  SAGCN Root     : {SAGCN_ROOT}")
    print(f"  FAISS Index    : {'[OK]' if FAISS_INDEX_PATH.exists() else '[MISSING]'} {FAISS_INDEX_PATH.name}")
    print(f"  Metadata       : {'[OK]' if METADATA_PATH.exists() else '[MISSING]'} {METADATA_PATH.name}")
    print(f"  Profiles       : {'[OK]' if PROFILES_PATH.exists() else '[MISSING]'} {PROFILES_PATH.name}")
    print(f"  ABSA Model     : {'[OK]' if ABSA_MODEL_PATH.exists() else '[MISSING]'} {ABSA_MODEL_PATH.name}")
    print(f"  Embedding Model: {EMBEDDING_MODEL}")
    print(f"  Admin Password : {'*' * len(ADMIN_PASSWORD)}")
    print(f"  Allowed Origins: {ALLOWED_ORIGINS}")
    print("=" * 60)
