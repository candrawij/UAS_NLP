"""
backend/main.py
Entry point FastAPI.
Jalankan dari folder E:\\Web Kemah\\ dengan:
  uvicorn backend.main:app --reload --port 8000
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import ALLOWED_ORIGINS
from backend.models import HealthResponse
from backend.routers import recommend, places, admin, absa, ner, dashboard
from backend.services.recommender import recommender_service
from backend.services.absa_service import absa_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load semua resource saat server start."""
    recommender_service.load()
    absa_service.load()
    yield
    # cleanup jika diperlukan


app = FastAPI(
    title="Camping Recommender API",
    description="API sistem rekomendasi tempat kemah berbasis ulasan Google Maps — camping-website project",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — izinkan frontend Next.js mengakses backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Daftarkan semua router
app.include_router(recommend.router)
app.include_router(places.router)
app.include_router(admin.router)
app.include_router(absa.router)
app.include_router(ner.router)
app.include_router(dashboard.router)


@app.get("/api/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Cek apakah backend dan semua resource siap."""
    return HealthResponse(
        status="ok" if recommender_service.is_loaded else "loading",
        index_loaded=recommender_service.is_loaded,
        total_places=recommender_service.total_places,
        is_model_loaded=recommender_service.is_loaded,
    )
