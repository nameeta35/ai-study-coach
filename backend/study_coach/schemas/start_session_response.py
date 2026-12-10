from uuid import UUID

from pydantic import BaseModel


class StartSessionResponse(BaseModel):
    session_id: UUID
