class ApplicationError(Exception):
    """An expected application failure with a client-safe message."""


class ArticleNotFound(ApplicationError):
    def __init__(self) -> None:
        super().__init__("Article not found")


class IdempotencyConflict(ApplicationError):
    def __init__(self) -> None:
        super().__init__("This idempotency key was already used for a different request.")


class DatabaseUnavailable(ApplicationError):
    """A database operation could not complete due to an operational failure."""


class FeatureNotConfigured(ApplicationError):
    """The feature is missing required runtime settings."""


class SessionNotFound(ApplicationError):
    def __init__(self) -> None:
        super().__init__("Session not found")
