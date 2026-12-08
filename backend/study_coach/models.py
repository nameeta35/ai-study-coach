from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Text, Uuid, false, text
from sqlalchemy.orm import Mapped, mapped_column

from study_coach.db import Base


class ArticleRecord(Base):
    __tablename__ = "articles"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, server_default=text("gen_random_uuid()"))
    title: Mapped[str] = mapped_column(Text)
    url: Mapped[str] = mapped_column(Text)
    is_starter: Mapped[bool] = mapped_column(Boolean, server_default=false())


class LibraryEntry(Base):
    __tablename__ = "library_entries"

    learner_id: Mapped[str] = mapped_column(Text, primary_key=True)
    article_id: Mapped[UUID] = mapped_column(ForeignKey("articles.id"), primary_key=True)
