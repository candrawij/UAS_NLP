"""
backend/routers/admin.py
/api/admin/* — terproteksi dengan ADMIN_PASSWORD dari .env
"""
import json
from urllib.parse import unquote
from fastapi import APIRouter, HTTPException, Header
from typing import Optional

from backend.config import ADMIN_PASSWORD, SAGCN_ROOT
from backend.models import PlaceCreateRequest, PlaceUpdateRequest
from backend.services import place_service

router = APIRouter(prefix="/api/admin", tags=["Admin"])


def _verify_admin(x_admin_password: Optional[str] = Header(None)):
    """Verifikasi password admin dari header X-Admin-Password."""
    if x_admin_password != ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="Password admin salah.")


@router.get("/places")
async def admin_list_places(x_admin_password: Optional[str] = Header(None)):
    """Daftar semua tempat (admin view)."""
    _verify_admin(x_admin_password)
    return {"places": place_service.get_all()}


@router.post("/places", status_code=201)
async def admin_create_place(
    body: PlaceCreateRequest,
    x_admin_password: Optional[str] = Header(None),
):
    """Tambah tempat baru ke katalog."""
    _verify_admin(x_admin_password)
    try:
        new_place = place_service.create(body.model_dump())
        return {"message": "Tempat berhasil ditambahkan.", "place": new_place}
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.put("/places/{nama_tempat}")
async def admin_update_place(
    nama_tempat: str,
    body: PlaceUpdateRequest,
    x_admin_password: Optional[str] = Header(None),
):
    """Edit data tempat berdasarkan nama."""
    _verify_admin(x_admin_password)
    nama_decoded = unquote(nama_tempat)
    updated = place_service.update(nama_decoded, body.model_dump())
    if not updated:
        raise HTTPException(status_code=404, detail=f"Tempat '{nama_decoded}' tidak ditemukan.")
    return {"message": "Tempat berhasil diupdate.", "place": updated}


@router.delete("/places/{nama_tempat}")
async def admin_delete_place(
    nama_tempat: str,
    x_admin_password: Optional[str] = Header(None),
):
    """Hapus tempat dari katalog."""
    _verify_admin(x_admin_password)
    nama_decoded = unquote(nama_tempat)
    deleted = place_service.delete(nama_decoded)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Tempat '{nama_decoded}' tidak ditemukan.")
    return {"message": f"Tempat '{nama_decoded}' berhasil dihapus."}


@router.post("/rebuild-index")
async def admin_rebuild_index(x_admin_password: Optional[str] = Header(None)):
    """
    Trigger reload data dari disk (setelah pipeline SAGCN di-run ulang).
    Catatan: Untuk rebuild penuh FAISS index, restart backend secara manual.
    """
    _verify_admin(x_admin_password)
    from backend.services.recommender import recommender_service
    recommender_service.reload_profiles()
    return {
        "message": "Profiles berhasil di-reload dari disk.",
        "total_places": recommender_service.total_places,
    }


@router.get("/places/{nama_tempat}/reviews", response_model=None)
async def admin_get_reviews(
    nama_tempat: str,
    x_admin_password: Optional[str] = Header(None),
):
    """Ambil daftar ulasan dari NLP untuk tempat tertentu."""
    _verify_admin(x_admin_password)
    nama_decoded = unquote(nama_tempat)
    
    import csv
    import ast
    from backend.config import SAGCN_ROOT
    from backend.models import ReviewListResponse, ReviewItem
    
    reviews_path = SAGCN_ROOT / "data" / "processed" / "reviews_tagged.csv"
    if not reviews_path.exists():
        raise HTTPException(status_code=404, detail="File reviews_tagged.csv tidak ditemukan di SAGCN.")
        
    reviews = []
    
    try:
        with open(reviews_path, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("Nama_Tempat", "").lower() == nama_decoded.lower():
                    # Parse aspek
                    aspek = []
                    aspek_str = row.get("Aspek_Relevan", "").strip()
                    if aspek_str and aspek_str != "nan":
                        try:
                            aspek = ast.literal_eval(aspek_str)
                        except:
                            pass
                            
                    # Parse rating
                    try:
                        rating = float(row.get("Rating_Teks", 0.0))
                    except ValueError:
                        rating = 0.0
                        
                    teks = str(row.get("Teks_Bersih", ""))
                    if teks.lower() == "nan":
                        teks = ""
                        
                    reviews.append(ReviewItem(
                        teks=teks,
                        rating=rating,
                        waktu=str(row.get("Waktu", "")),
                        sentimen=str(row.get("Sentimen", "netral")),
                        aspek_relevan=aspek
                    ))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal membaca CSV: {str(e)}")
        
    # Sort by date descending (assuming Waktu is YYYY-MM-DD string)
    reviews.sort(key=lambda x: x.waktu, reverse=True)
        
    return ReviewListResponse(
        nama_tempat=nama_decoded,
        total_reviews=len(reviews),
        reviews=reviews
    )


@router.get("/evaluation")
async def admin_get_evaluation(x_admin_password: Optional[str] = Header(None)):
    """
    Ambil data hasil evaluasi sistem rekomendasi dari folder SAGCN.
    Membaca results.json (metrik per-query & aggregate) dan ground_truth.json.
    """
    _verify_admin(x_admin_password)

    results_path     = SAGCN_ROOT / "evaluation" / "results.json"
    ground_truth_path = SAGCN_ROOT / "evaluation" / "ground_truth.json"

    if not results_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"File results.json tidak ditemukan di: {results_path}"
        )
    if not ground_truth_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"File ground_truth.json tidak ditemukan di: {ground_truth_path}"
        )

    try:
        with open(results_path, encoding="utf-8") as f:
            results = json.load(f)
        with open(ground_truth_path, encoding="utf-8") as f:
            ground_truth = json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal membaca file evaluasi: {str(e)}")

    # Buat lookup ground truth berdasarkan query_id
    gt_lookup = {item["query_id"]: item["tempat_relevan"] for item in ground_truth}

    # Gabungkan per-query dengan ground truth
    per_query_enriched = []
    for item in results.get("per_query", []):
        enriched = {**item}
        enriched["relevant"] = gt_lookup.get(item["query_id"], item.get("relevant", []))
        per_query_enriched.append(enriched)

    return {
        "aggregate": results.get("aggregate", {}),
        "per_query": per_query_enriched,
        "total_queries": len(per_query_enriched),
        "eval_source": str(results_path),
    }
