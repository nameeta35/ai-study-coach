from uuid import UUID

from pydantic import BaseModel


class StartSessionRequest(BaseModel):
    article_id: UUID


class StartSessionResponse(BaseModel):
    session_id: UUID
