from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class GenerateMode(str, Enum):
    MINIMAL = "minimal"
    GUIDED = "guided"


class AspectRatio(str, Enum):
    PORTRAIT = "9:16"
    LANDSCAPE = "16:9"
    SQUARE = "1:1"


class GenerateRequest(BaseModel):
    """Request para criar um novo job de geracao."""

    mode: GenerateMode = Field(
        default=GenerateMode.MINIMAL,
        description="Modo de geracao: minimal ou guided"
    )

    # Obrigatorio
    product_image_url: str = Field(
        ...,
        description="URL da imagem do produto"
    )

    # Modo minimal
    niche: Optional[str] = Field(
        default=None,
        description="Nicho do produto (skincare, tech, fitness, etc.)"
    )

    # Modo guided
    avatar_id: Optional[str] = Field(
        default=None,
        description="ID do avatar selecionado"
    )
    setting: Optional[str] = Field(
        default=None,
        description="Cenario para o video"
    )
    tone: Optional[str] = Field(
        default=None,
        description="Tom do video (casual, entusiasta, profissional)"
    )

    # Campos do modelo original (para compatibilidade)
    character_image_url: Optional[str] = Field(
        default=None,
        description="URL da imagem de referencia do personagem"
    )
    character_description: Optional[str] = Field(
        default=None,
        description="Descricao do personagem"
    )
    setting_description: Optional[str] = Field(
        default=None,
        description="Descricao do cenario"
    )
    video_dialogue: Optional[str] = Field(
        default=None,
        description="Dialogo/fala do personagem"
    )

    # Configuracao
    aspect_ratio: AspectRatio = Field(
        default=AspectRatio.PORTRAIT,
        description="Proporcao do video"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "mode": "minimal",
                "product_image_url": "https://example.com/product.jpg",
                "niche": "skincare",
                "aspect_ratio": "9:16"
            }
        }
