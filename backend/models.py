"""
backend/models.py
Pydantic models untuk request dan response API.
"""
from pydantic import BaseModel, Field, model_validator
from typing import Optional


# ── Request ───────────────────────────────────────────────────────────────────

class RecommendRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Query teks bebas dari pengguna",
        examples=["tempat kemah sejuk dengan pemandangan gunung"]
    )
    k: int = Field(
        default=10,
        ge=1,
        le=20,
        description="Jumlah hasil yang dikembalikan"
    )

class AbsaRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=10,
        description="Teks ulasan untuk diuji sentimen aspeknya",
        examples=["Tempat camping ini pemandangannya indah sekali tapi toiletnya kotor"]
    )



# ── Response ──────────────────────────────────────────────────────────────────

class AspekDetail(BaseModel):
    frekuensi: int
    skor: float
    positif: int = 0
    negatif: int = 0
    netral: int = 0
    sentimen_dominan: str = "positif"

    @model_validator(mode='before')
    @classmethod
    def compute_sentimen_dominan(cls, data: dict) -> dict:
        if isinstance(data, dict) and "sentimen_dominan" not in data:
            pos = data.get("positif", 0)
            neg = data.get("negatif", 0)
            net = data.get("netral", 0)
            if neg > pos and neg > net:
                data["sentimen_dominan"] = "negatif"
            elif net > pos and net > neg:
                data["sentimen_dominan"] = "netral"
            else:
                data["sentimen_dominan"] = "positif"
        return data


class PlaceSummary(BaseModel):
    """Digunakan di hasil rekomendasi (list)"""
    rank:           int
    nama_tempat:    str
    lokasi:         str
    similarity:     float
    final_score:    float
    rating_rata2:   float
    jumlah_ulasan:  int
    gmaps_link:     Optional[str] = None
    photo_url:      Optional[str] = None
    aspek_cocok:    list[str]
    price_min:      Optional[int] = None


class PlaceDetail(BaseModel):
    """Digunakan di halaman detail tempat"""
    nama_tempat:    str
    lokasi:         str
    rating_rata2:   float
    jumlah_ulasan:  int
    gmaps_link:     Optional[str] = None
    photo_url:      Optional[str] = None
    whatsapp:       Optional[str] = None
    website:        Optional[str] = None
    facilities:     list[str] = []
    price_items:    list[dict] = []
    aspek_profil:   dict[str, AspekDetail] = {}
    teks_profil:    str = ""


class RecommendResponse(BaseModel):
    query:             str
    total_results:     int
    results:           list[PlaceSummary]
    duration_ms:       float
    suggested_queries: list[str] = []


class PlaceListResponse(BaseModel):
    total:   int
    places:  list[PlaceDetail]


class HealthResponse(BaseModel):
    status:        str
    index_loaded:  bool
    total_places:  int
    is_model_loaded:  bool


# ── Admin ──────────────────────────────────────────────────────────────────────

class AdminLoginRequest(BaseModel):
    password: str


class PlaceCreateRequest(BaseModel):
    nama_tempat:   str
    lokasi:        str
    rating_rata2:  float = 0.0
    jumlah_ulasan: int = 0
    gmaps_link:    Optional[str] = None
    photo_url:     Optional[str] = None
    whatsapp:      Optional[str] = None
    website:       Optional[str] = None
    facilities:    list[str] = []
    price_items:   list[dict] = []
    teks_profil:   str = ""


class PlaceUpdateRequest(PlaceCreateRequest):
    pass


class ReviewItem(BaseModel):
    teks: str
    rating: float
    waktu: str
    sentimen: str
    aspek_relevan: list[str]


class ReviewListResponse(BaseModel):
    nama_tempat: str
    total_reviews: int
    reviews: list[ReviewItem]

# ── ABSA ───────────────────────────────────────────────────────────────────────

class AbsaAspectResult(BaseModel):
    aspek: str
    sentimen: str
    kata_kunci: list[str]

class AbsaResponse(BaseModel):
    text: str
    results: list[AbsaAspectResult]
    summary: dict

class NerRequest(BaseModel):
    text: str = Field(..., description="Teks ulasan untuk diproses NER")

class NerEntity(BaseModel):
    start: int
    end: int
    label: str
    text: str

class NerResponse(BaseModel):
    text: str
    entities: list[NerEntity]

class BatchAbsaRequest(BaseModel):
    texts: list[str]

class BatchAbsaResponse(BaseModel):
    results: list[AbsaResponse]

