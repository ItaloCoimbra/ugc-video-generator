from pydantic import BaseModel
from typing import List


class Niche(BaseModel):
    """Schema de um nicho."""
    id: str
    name: str
    name_pt: str
    description: str
    default_settings: List[str]
    default_tone: str
    example_dialogues: List[str]


class Setting(BaseModel):
    """Schema de um cenario."""
    id: str
    name: str
    description: str


class Tone(BaseModel):
    """Schema de um tom."""
    id: str
    name: str
    description: str


class NicheListResponse(BaseModel):
    """Response com lista de nichos."""
    niches: List[Niche]
    settings: List[Setting]
    tones: List[Tone]
