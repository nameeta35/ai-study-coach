from fastapi import HTTPException, status


class ArticleNotFoundHTTPError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found")


class StudySessionsNotConfiguredHTTPError(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Study sessions are not configured",
        )


class StudySessionsUnavailableHTTPError(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Study sessions are unavailable",
        )
