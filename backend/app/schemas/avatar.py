from pydantic import BaseModel
from typing import List, Optional


class Avatar(BaseModel):
    """Schema de um avatar."""
    id: str
    name: str
    style: str
    image_url: str
    thumbnail_url: str
    description: str
    tags: List[str]
    niches: List[str]
    settings_affinity: List[str]
    default_tone: str


class AvatarListResponse(BaseModel):
    """Response com lista de avatares."""
    avatars: List[Avatar]
    total: int


class AvatarResponse(BaseModel):
    """Response com um avatar."""
    avatar: Avatar
