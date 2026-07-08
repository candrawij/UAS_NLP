"""
backend/services/ner_service.py
Service untuk memuat dan melayani model NER (RuleBasedNER).
"""
import sys
import time
from pathlib import Path

# Daftarkan src ke sys.path agar joblib bisa unpickle model dengan benar
base_dir = Path(__file__).resolve().parent.parent.parent
src_dir = base_dir / 'src'
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

# Alias module 'ner_entity_extractor' untuk melayani pickling model
try:
    import ner_entity_extractor
    sys.modules['ner_entity_extractor'] = ner_entity_extractor
    from ner_entity_extractor import RuleBasedNER
except ImportError:
    from src.ner_entity_extractor import RuleBasedNER

class NERService:
    def __init__(self):
        self.model = None
        self.is_loaded = False

    def load(self):
        try:
            print("[NERService] Loading NER model...")
            model_path = base_dir / 'models' / 'ner_model.joblib'
            self.model = RuleBasedNER.load(path=model_path)
            self.is_loaded = True
            print("[NERService] [OK] Siap.")
        except Exception as e:
            print(f"[NERService] [ERROR] Gagal load model: {e}")
            self.is_loaded = False

    def predict(self, text: str) -> list[dict]:
        if not self.is_loaded or not self.model:
            raise RuntimeError("Model NER belum dimuat")
        return self.model.predict(text)

ner_service = NERService()

