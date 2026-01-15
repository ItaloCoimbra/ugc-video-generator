import asyncio
from datetime import datetime
from uuid import UUID
from celery import Task
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
import os

from app.workers.celery_app import celery_app
from app.models.job import Job, JobStatus
from app.services import (
    CloudinaryService,
    OpenAIVisionService,
    OpenAIPromptsService,
    KieImageService,
    KieVideoService,
    avatar_service,
)


# Engine separado para o worker (Celery roda em processo separado)
database_url = os.getenv("DATABASE_URL", "postgresql+asyncpg://ugc_user:ugc_password@localhost:5432/ugc_video")
worker_engine = create_async_engine(database_url, echo=False)
worker_session_maker = async_sessionmaker(worker_engine, class_=AsyncSession)


async def update_job_status(
    session: AsyncSession,
    job_id: UUID,
    status: JobStatus,
    progress: int,
    message: str = None,
    **kwargs
):
    """Atualiza status do job no banco."""
    result = await session.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one()

    job.status = status.value
    job.progress = progress
    job.current_step = status.value
    job.step_message = message
    job.updated_at = datetime.utcnow()

    # Campos extras (result_image_url, error, etc.)
    for key, value in kwargs.items():
        if hasattr(job, key):
            setattr(job, key, value)

    await session.commit()
    return job


async def process_video_generation(job_id: UUID):
    """
    Pipeline completo de geracao de video.

    Etapas:
    1. UPLOADING (10%) - Upload para Cloudinary
    2. ANALYZING (25%) - GPT-4o Vision analisa imagens
    3. GENERATING_PROMPTS (40%) - GPT-4.1 gera prompts
    4. CREATING_IMAGE (60%) - Kie.ai Nanobanana gera imagem
    5. CREATING_VIDEO (80%) - Kie.ai VEO 3 gera video
    6. COMPLETED (100%) - Finalizado
    """

    # Inicializa services
    cloudinary_service = CloudinaryService()
    vision_service = OpenAIVisionService()
    prompts_service = OpenAIPromptsService()
    image_service = KieImageService()
    video_service = KieVideoService()

    async with worker_session_maker() as session:
        try:
            # Carrega job do banco
            result = await session.execute(select(Job).where(Job.id == job_id))
            job = result.scalar_one()

            # ========== RESOLVE AVATAR (modo minimal) ==========
            avatar = None
            character_image = job.character_image_url

            if job.mode == "minimal" and job.niche:
                # Seleciona avatar automaticamente se nao tiver character_image
                if not character_image and job.avatar_id:
                    avatar = avatar_service.get_avatar_by_id(job.avatar_id)
                elif not character_image:
                    avatar = avatar_service.select_avatar_for_niche(job.niche)

                if avatar:
                    character_image = avatar.image_url

            elif job.avatar_id:
                # Modo guided com avatar selecionado
                avatar = avatar_service.get_avatar_by_id(job.avatar_id)
                if avatar and not character_image:
                    character_image = avatar.image_url

            # ========== STEP 1: UPLOADING ==========
            await update_job_status(
                session, job_id, JobStatus.UPLOADING, 10,
                "Fazendo upload das imagens..."
            )

            character_url = None
            product_url = None

            if character_image:
                character_url = await cloudinary_service.upload_from_url(
                    character_image
                )

            if job.product_image_url:
                product_url = await cloudinary_service.upload_from_url(
                    job.product_image_url
                )

            # ========== STEP 2: ANALYZING ==========
            await update_job_status(
                session, job_id, JobStatus.ANALYZING, 25,
                "Analisando imagens com IA..."
            )

            image_analysis = await vision_service.analyze_images(
                character_url=character_url,
                product_url=product_url
            )

            # ========== STEP 3: GENERATING PROMPTS ==========
            await update_job_status(
                session, job_id, JobStatus.GENERATING_PROMPTS, 40,
                "Gerando prompts criativos..."
            )

            # Resolve descricoes baseado em avatar/nicho ou valores do job
            character_desc = job.character_description
            if not character_desc and avatar:
                character_desc = avatar.description
            if not character_desc:
                character_desc = "Person presenting the product"

            setting_desc = job.setting_description or job.setting
            if not setting_desc and job.niche:
                setting_desc = avatar_service.get_default_setting(job.niche, avatar)
            if not setting_desc:
                setting_desc = "Clean, modern setting"

            dialogue = job.video_dialogue
            if not dialogue and job.niche:
                dialogue = avatar_service.get_default_dialogue(job.niche)
            if not dialogue:
                dialogue = "Check out this amazing product!"

            prompts_result = await prompts_service.generate_prompts(
                image_analysis=image_analysis,
                character_description=character_desc,
                setting_description=setting_desc,
                video_dialogue=dialogue,
                aspect_ratio=job.aspect_ratio
            )

            scenes = prompts_result.get("scenes", [])
            image_prompt = scenes[0]["prompt"] if len(scenes) > 0 else ""
            video_prompt = scenes[1]["prompt"] if len(scenes) > 1 else ""

            # Salva prompts no job
            await update_job_status(
                session, job_id, JobStatus.GENERATING_PROMPTS, 45,
                "Prompts gerados!",
                image_prompt=image_prompt,
                video_prompt=video_prompt
            )

            # ========== STEP 4: CREATING IMAGE ==========
            await update_job_status(
                session, job_id, JobStatus.CREATING_IMAGE, 60,
                "Criando imagem do video..."
            )

            generated_image_url = await image_service.create_image(
                prompt=image_prompt,
                character_ref=character_url,
                product_ref=product_url,
                aspect_ratio=job.aspect_ratio
            )

            # Salva imagem no job
            await update_job_status(
                session, job_id, JobStatus.CREATING_IMAGE, 70,
                "Imagem criada!",
                result_image_url=generated_image_url
            )

            # ========== STEP 5: CREATING VIDEO ==========
            await update_job_status(
                session, job_id, JobStatus.CREATING_VIDEO, 80,
                "Gerando video (pode levar alguns minutos)..."
            )

            generated_video_url = await video_service.create_video(
                prompt=video_prompt,
                image_url=generated_image_url,
                aspect_ratio=job.aspect_ratio
            )

            # ========== STEP 6: COMPLETED ==========
            await update_job_status(
                session, job_id, JobStatus.COMPLETED, 100,
                "Video gerado com sucesso!",
                result_video_url=generated_video_url,
                completed_at=datetime.utcnow()
            )

            return {
                "success": True,
                "job_id": str(job_id),
                "image_url": generated_image_url,
                "video_url": generated_video_url
            }

        except Exception as e:
            # Em caso de erro, marca job como failed
            await update_job_status(
                session, job_id, JobStatus.FAILED, 0,
                f"Erro: {str(e)}",
                error=str(e)
            )
            raise


@celery_app.task(bind=True, name="generate_video")
def generate_video_task(self: Task, job_id: str):
    """
    Task Celery que executa a geracao de video.

    Celery nao suporta async nativamente, entao usamos asyncio.run()
    para executar a coroutine.
    """
    job_uuid = UUID(job_id)
    return asyncio.run(process_video_generation(job_uuid))
