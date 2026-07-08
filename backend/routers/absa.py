"""
backend/routers/absa.py
Router untuk prediksi Aspect-Based Sentiment Analysis.
"""
import time
from fastapi import APIRouter, HTTPException
from backend.models import AbsaRequest, AbsaResponse, BatchAbsaRequest, BatchAbsaResponse
from backend.services.absa_service import absa_service

router = APIRouter(prefix="/api/absa", tags=["ABSA"])

@router.post("/predict", response_model=AbsaResponse)
async def predict_absa(req: AbsaRequest):
    if not absa_service.is_loaded:
        raise HTTPException(
            status_code=503, 
            detail="Model ABSA belum siap. Silakan coba lagi nanti."
        )

    t_start = time.perf_counter()
    try:
        results = absa_service.predict(req.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal memprediksi: {str(e)}")

    n_pos = sum(1 for r in results if r["sentimen"] == "positif")
    n_neg = sum(1 for r in results if r["sentimen"] == "negatif")
    n_net = sum(1 for r in results if r["sentimen"] == "netral")
    n_total = len(results)
    
    score = ((n_pos - n_neg) / n_total * 100) if n_total > 0 else 0
    verdict = "Positif" if score >= 20 else ("Negatif" if score < -10 else "Campuran")

    duration_ms = (time.perf_counter() - t_start) * 1000

    summary = {
        "total_aspek": n_total,
        "positif": n_pos,
        "negatif": n_neg,
        "netral": n_net,
        "skor_bersih": round(score, 1),
        "kesan": verdict,
        "duration_ms": round(duration_ms, 2)
    }

    return AbsaResponse(
        text=req.text,
        results=results,
        summary=summary
    )
@router.post("/batch-predict", response_model=BatchAbsaResponse)
async def batch_predict_absa(req: BatchAbsaRequest):
    if not absa_service.is_loaded:
        raise HTTPException(
            status_code=503, 
            detail="Model ABSA belum siap. Silakan coba lagi nanti."
        )

    responses = []
    for text in req.texts:
        try:
            results = absa_service.predict(text)
            n_pos = sum(1 for r in results if r["sentimen"] == "positif")
            n_neg = sum(1 for r in results if r["sentimen"] == "negatif")
            n_net = sum(1 for r in results if r["sentimen"] == "netral")
            n_total = len(results)
            
            score = ((n_pos - n_neg) / n_total * 100) if n_total > 0 else 0
            verdict = "Positif" if score >= 20 else ("Negatif" if score < -10 else "Campuran")

            summary = {
                "total_aspek": n_total,
                "positif": n_pos,
                "negatif": n_neg,
                "netral": n_net,
                "skor_bersih": round(score, 1),
                "kesan": verdict,
                "duration_ms": 0
            }

            responses.append(AbsaResponse(
                text=text,
                results=results,
                summary=summary
            ))
        except Exception as e:
            responses.append(AbsaResponse(
                text=text,
                results=[],
                summary={"error": str(e)}
            ))

    return BatchAbsaResponse(results=responses)
