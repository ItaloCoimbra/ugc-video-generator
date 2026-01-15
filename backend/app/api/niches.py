from fastapi import APIRouter

from app.services.avatar_service import avatar_service
from app.schemas.niche import NicheListResponse

router = APIRouter()


@router.get("/niches", response_model=NicheListResponse)
async def list_niches():
    """
    Lista todos os nichos, cenarios e tons disponiveis.

    Use este endpoint para popular dropdowns no frontend.
    """
    return NicheListResponse(
        niches=avatar_service.get_all_niches(),
        settings=avatar_service.get_all_settings(),
        tones=avatar_service.get_all_tones()
    )
