from uuid import UUID

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint, Uuid, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from study_coach.db import Base


class StudySession(Base):
    __tablename__ = "study_sessions"
    __table_args__ = (
        UniqueConstraint("learner_id", "idempotency_key", name="uq_study_session_learner_key"),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid, primary_key=True, server_default=text("gen_random_uuid()")
    )
    learner_id: Mapped[str] = mapped_column(Text)
    article_id: Mapped[UUID] = mapped_column(ForeignKey("articles.id"))
    idempotency_key: Mapped[str] = mapped_column(String(255))
    stage: Mapped[str] = mapped_column(Text, server_default="mental_map")


class StudyContent(Base):
    __tablename__ = "study_content"

    article_id: Mapped[UUID] = mapped_column(ForeignKey("articles.id"), primary_key=True)
    mental_map: Mapped[dict[str, str]] = mapped_column(JSONB)
    recall_questions: Mapped[list[str]] = mapped_column(ARRAY(Text))
