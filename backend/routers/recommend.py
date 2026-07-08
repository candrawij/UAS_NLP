"""
backend/routers/recommend.py
POST /api/recommend — endpoint utama rekomendasi.
"""
from fastapi import APIRouter, HTTPException
from backend.models import RecommendRequest, RecommendResponse
from backend.services.recommender import recommender_service

router = APIRouter(prefix="/api", tags=["Recommendation"])


@router.post("/recommend", response_model=RecommendResponse)
async def recommend(request: RecommendRequest):
    """
    Terima query teks bebas, kembalikan daftar tempat yang direkomendasikan
    beserta suggested queries berdasarkan aspek yang terdeteksi.
    """
    if not recommender_service.is_loaded:
        raise HTTPException(status_code=503, detail="Service belum siap. Coba lagi sebentar.")

    try:
        results, duration_ms, suggested_queries = recommender_service.recommend(
            query=request.query,
            k=request.k,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return RecommendResponse(
        query=request.query,
        total_results=len(results),
        results=results,
        duration_ms=duration_ms,
        suggested_queries=suggested_queries,
    )
