from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.job import Job
from app.schemas.generate import GenerateRequest
from app.schemas.job import CreateJobResponse, JobStatus
from app.workers.tasks import generate_video_task

router = APIRouter()


@router.post("/generate", response_model=CreateJobResponse)
async def create_generation_job(
    request: GenerateRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Cria um novo job de geracao de video UGC.

    O job e processado de forma assincrona pelo worker Celery.
    Use GET /api/jobs/{job_id} para acompanhar o progresso.
    """

    # Validacao basica
    if not request.product_image_url:
        raise HTTPException(
            status_code=400,
            detail="product_image_url e obrigatorio"
        )

    # Cria job no banco
    job = Job(
        mode=request.mode.value,
        product_image_url=request.product_image_url,
        niche=request.niche,
        avatar_id=request.avatar_id,
        setting=request.setting,
        tone=request.tone,
        aspect_ratio=request.aspect_ratio.value,
        character_image_url=request.character_image_url,
        character_description=request.character_description,
        setting_description=request.setting_description,
        video_dialogue=request.video_dialogue,
        status=JobStatus.QUEUED.value,
        progress=0,
        current_step=JobStatus.QUEUED.value,
        step_message="Aguardando processamento...",
    )

    db.add(job)
    await db.commit()
    await db.refresh(job)

    # Envia para fila do Celery
    generate_video_task.delay(str(job.id))

    return CreateJobResponse(
        job_id=job.id,
        status=JobStatus.QUEUED,
        message="Job criado com sucesso. Use GET /api/jobs/{job_id} para acompanhar."
    )
