import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
import enum

from app.database import Base


class JobStatus(str, enum.Enum):
    QUEUED = "queued"
    UPLOADING = "uploading"
    ANALYZING = "analyzing"
    GENERATING_PROMPTS = "generating_prompts"
    CREATING_IMAGE = "creating_image"
    CREATING_VIDEO = "creating_video"
    COMPLETED = "completed"
    FAILED = "failed"


class GenerateMode(str, enum.Enum):
    MINIMAL = "minimal"
    GUIDED = "guided"


class Job(Base):
    __tablename__ = "jobs"

    # Primary key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    # Status tracking
    status: Mapped[str] = mapped_column(
        String(50),
        default=JobStatus.QUEUED.value
    )
    progress: Mapped[int] = mapped_column(Integer, default=0)
    current_step: Mapped[str] = mapped_column(String(50), nullable=True)
    step_message: Mapped[str] = mapped_column(Text, nullable=True)

    # Input data
    mode: Mapped[str] = mapped_column(String(20))
    product_image_url: Mapped[str] = mapped_column(Text)
    niche: Mapped[str] = mapped_column(String(50), nullable=True)
    avatar_id: Mapped[str] = mapped_column(String(50), nullable=True)
    setting: Mapped[str] = mapped_column(String(50), nullable=True)
    tone: Mapped[str] = mapped_column(String(50), nullable=True)
    aspect_ratio: Mapped[str] = mapped_column(String(10), default="9:16")

    # Character/Product descriptions
    character_description: Mapped[str] = mapped_column(Text, nullable=True)
    setting_description: Mapped[str] = mapped_column(Text, nullable=True)
    video_dialogue: Mapped[str] = mapped_column(Text, nullable=True)
    character_image_url: Mapped[str] = mapped_column(Text, nullable=True)

    # Result data
    result_image_url: Mapped[str] = mapped_column(Text, nullable=True)
    result_video_url: Mapped[str] = mapped_column(Text, nullable=True)
    image_prompt: Mapped[str] = mapped_column(Text, nullable=True)
    video_prompt: Mapped[str] = mapped_column(Text, nullable=True)
    error: Mapped[str] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
