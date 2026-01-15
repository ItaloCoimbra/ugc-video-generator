from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.database import get_db
from app.models.job import Job
from app.schemas.job import JobResponse, JobResult, JobStatus

router = APIRouter()


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job_status(
    job_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Retorna o status atual de um job de geracao.

    Use este endpoint para fazer polling e acompanhar o progresso.
    """

    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()

    if not job:
        raise HTTPException(
            status_code=404,
            detail=f"Job {job_id} nao encontrado"
        )

    # Monta result se completo
    job_result = None
    if job.status == JobStatus.COMPLETED.value and job.result_video_url:
        job_result = JobResult(
            image_url=job.result_image_url,
            video_url=job.result_video_url,
            image_prompt=job.image_prompt or "",
            video_prompt=job.video_prompt or "",
        )

    return JobResponse(
        job_id=job.id,
        status=JobStatus(job.status),
        progress=job.progress,
        current_step=job.current_step or job.status,
        step_message=job.step_message,
        result=job_result,
        error=job.error if job.status == JobStatus.FAILED.value else None,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )
