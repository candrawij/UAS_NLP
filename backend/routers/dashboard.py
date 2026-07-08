"""
backend/routers/dashboard.py
Router untuk metrik evaluasi model (Dashboard).
"""
import json
from pathlib import Path
from fastapi import APIRouter

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

BASE_DIR = Path(__file__).resolve().parent.parent.parent

@router.get("/metrics")
async def get_metrics():
    absa_eval_path = BASE_DIR / "data" / "processed" / "absa_evaluation.json"
    ner_eval_path = BASE_DIR / "data" / "ner" / "ner_evaluation.json"

    absa_metrics = {}
    if absa_eval_path.exists():
        with open(absa_eval_path, "r", encoding="utf-8") as f:
            absa_metrics = json.load(f)

    ner_metrics = {}
    if ner_eval_path.exists():
        with open(ner_eval_path, "r", encoding="utf-8") as f:
            ner_data = json.load(f)
            ner_metrics = ner_data.get("metrics", {})

    return {
        "absa": absa_metrics,
        "ner": ner_metrics
    }
