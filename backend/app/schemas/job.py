from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid


class JobStatus(str, Enum):
    QUEUED = "queued"
    UPLOADING = "uploading"
    ANALYZING = "analyzing"
    GENERATING_PROMPTS = "generating_prompts"
    CREATING_IMAGE = "creating_image"
    CREATING_VIDEO = "creating_video"
    COMPLETED = "completed"
    FAILED = "failed"


# Mapeamento status -> progresso
STATUS_PROGRESS = {
    JobStatus.QUEUED: 0,
    JobStatus.UPLOADING: 10,
    JobStatus.ANALYZING: 25,
    JobStatus.GENERATING_PROMPTS: 40,
    JobStatus.CREATING_IMAGE: 60,
    JobStatus.CREATING_VIDEO: 80,
    JobStatus.COMPLETED: 100,
    JobStatus.FAILED: 0,
}

# Mapeamento status -> mensagem
STATUS_MESSAGES = {
    JobStatus.QUEUED: "Aguardando processamento...",
    JobStatus.UPLOADING: "Fazendo upload das imagens...",
    JobStatus.ANALYZING: "Analisando imagens com IA...",
    JobStatus.GENERATING_PROMPTS: "Gerando prompts criativos...",
    JobStatus.CREATING_IMAGE: "Criando imagem do video...",
    JobStatus.CREATING_VIDEO: "Gerando video (pode levar alguns minutos)...",
    JobStatus.COMPLETED: "Video gerado com sucesso!",
    JobStatus.FAILED: "Erro ao processar o video.",
}


class JobResult(BaseModel):
    """Resultado de um job completo."""
    image_url: str
    video_url: str
    image_prompt: str
    video_prompt: str


class JobResponse(BaseModel):
    """Response com status do job."""
    job_id: uuid.UUID
    status: JobStatus
    progress: int = Field(ge=0, le=100)
    current_step: str
    step_message: Optional[str] = None
    result: Optional[JobResult] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "job_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "creating_video",
                "progress": 80,
                "current_step": "creating_video",
                "step_message": "Gerando video (pode levar alguns minutos)...",
                "result": None,
                "error": None
            }
        }


class CreateJobResponse(BaseModel):
    """Response ao criar um novo job."""
    job_id: uuid.UUID
    status: JobStatus
    message: str = "Job criado com sucesso"
