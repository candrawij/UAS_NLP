"""
backend/services/place_service.py
Operasi CRUD pada place_profiles.json untuk admin panel.
"""
import json
from backend.config import PROFILES_PATH
from backend.services.recommender import recommender_service


def _load_profiles() -> list[dict]:
    with open(PROFILES_PATH, encoding="utf-8") as f:
        return json.load(f)


def _save_profiles(profiles: list[dict]):
    with open(PROFILES_PATH, "w", encoding="utf-8") as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)
    # Reload di recommender service juga
    recommender_service.reload_profiles()


def get_all() -> list[dict]:
    return _load_profiles()


def get_by_name(nama: str) -> dict | None:
    profiles = _load_profiles()
    for p in profiles:
        if p["nama_tempat"].lower() == nama.lower():
            return p
    return None


def create(data: dict) -> dict:
    profiles = _load_profiles()
    # Pastikan tidak ada duplikat
    for p in profiles:
        if p["nama_tempat"].lower() == data["nama_tempat"].lower():
            raise ValueError(f"Tempat '{data['nama_tempat']}' sudah ada.")
    # Inisialisasi aspek_profil kosong jika tidak disediakan
    if "aspek_profil" not in data:
        data["aspek_profil"] = {}
    profiles.append(data)
    _save_profiles(profiles)
    return data


def update(nama: str, data: dict) -> dict | None:
    profiles = _load_profiles()
    for i, p in enumerate(profiles):
        if p["nama_tempat"].lower() == nama.lower():
            # Pertahankan aspek_profil yang ada jika tidak diupdate
            if "aspek_profil" not in data:
                data["aspek_profil"] = p.get("aspek_profil", {})
            profiles[i] = {**p, **data}
            _save_profiles(profiles)
            return profiles[i]
    return None


def delete(nama: str) -> bool:
    profiles = _load_profiles()
    new_profiles = [p for p in profiles if p["nama_tempat"].lower() != nama.lower()]
    if len(new_profiles) == len(profiles):
        return False  # tidak ada yang dihapus
    _save_profiles(new_profiles)
    return True
