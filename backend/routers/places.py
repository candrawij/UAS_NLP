"""
backend/routers/places.py
GET /api/places        — semua tempat kemah
GET /api/places/{nama} — detail satu tempat
"""
from urllib.parse import unquote
from fastapi import APIRouter, HTTPException
from backend.models import PlaceDetail, PlaceListResponse
from backend.services.recommender import recommender_service

router = APIRouter(prefix="/api", tags=["Places"])


@router.get("/places", response_model=PlaceListResponse)
async def get_all_places():
    """Kembalikan semua tempat kemah di database."""
    places = recommender_service.get_all_places()
    return PlaceListResponse(total=len(places), places=places)


@router.get("/places/{nama_tempat}", response_model=PlaceDetail)
async def get_place_detail(nama_tempat: str):
    """
    Kembalikan detail satu tempat berdasarkan nama.
    Nama di-decode otomatis dari URL encoding.
    """
    nama_decoded = unquote(nama_tempat)
    place = recommender_service.get_place_by_name(nama_decoded)

    if not place:
        raise HTTPException(
            status_code=404,
            detail=f"Tempat '{nama_decoded}' tidak ditemukan.",
        )
    return place
