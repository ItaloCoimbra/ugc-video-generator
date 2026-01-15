from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.services.avatar_service import avatar_service
from app.schemas.avatar import AvatarListResponse, AvatarResponse

router = APIRouter()


@router.get("/avatars", response_model=AvatarListResponse)
async def list_avatars(
    niche: Optional[str] = Query(None, description="Filtrar por nicho")
):
    """
    Lista todos os avatares disponiveis.

    Opcionalmente filtra por nicho.
    """
    if niche:
        avatars = avatar_service.get_avatars_by_niche(niche)
    else:
        avatars = avatar_service.get_all_avatars()

    return AvatarListResponse(
        avatars=avatars,
        total=len(avatars)
    )


@router.get("/avatars/{avatar_id}", response_model=AvatarResponse)
async def get_avatar(avatar_id: str):
    """
    Retorna detalhes de um avatar especifico.
    """
    avatar = avatar_service.get_avatar_by_id(avatar_id)

    if not avatar:
        raise HTTPException(
            status_code=404,
            detail=f"Avatar {avatar_id} nao encontrado"
        )

    return AvatarResponse(avatar=avatar)
