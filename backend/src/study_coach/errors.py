from sqlalchemy.exc import SQLAlchemyError as DatabaseException

__all__ = ["ArticleNotFound", "DatabaseException", "IdempotencyConflict"]


class ArticleNotFound(Exception):
    """The requested article is unavailable to the learner."""


class IdempotencyConflict(Exception):
    """An idempotency key was reused for a different request in the same scope."""
