from uuid import UUID

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint, Uuid, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, foreign, mapped_column, relationship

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
    recall_questions: Mapped[list["RecallQuestion"]] = relationship(
        primaryjoin=lambda: StudyContent.article_id == foreign(RecallQuestion.article_id),
        order_by=lambda: RecallQuestion.position,
        viewonly=True,
    )


class RecallQuestion(Base):
    __tablename__ = "recall_questions"
    __table_args__ = (
        UniqueConstraint("article_id", "position", name="uq_question_article_position"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    article_id: Mapped[UUID] = mapped_column(ForeignKey("articles.id"))
    question_text: Mapped[str] = mapped_column(Text)
    position: Mapped[int]
