"""
backend/routers/ner.py
Router untuk prediksi Named Entity Recognition (NER).
"""
from fastapi import APIRouter, HTTPException
from backend.models import NerRequest, NerResponse
from backend.services.ner_service import ner_service

router = APIRouter(prefix="/api/ner", tags=["NER"])

@router.post("/predict", response_model=NerResponse)
async def predict_ner(req: NerRequest):
    if not ner_service.is_loaded:
        ner_service.load()
        if not ner_service.is_loaded:
            raise HTTPException(
                status_code=503, 
                detail="Model NER belum siap. Silakan coba lagi nanti."
            )

    try:
        entities = ner_service.predict(req.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal memprediksi NER: {str(e)}")

    return NerResponse(
        text=req.text,
        entities=entities
    )
