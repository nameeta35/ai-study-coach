from uuid import UUID

from pydantic import BaseModel


class StartSessionRequest(BaseModel):
    article_id: UUID


class StartSessionResponse(BaseModel):
    session_id: UUID


class RecallQuestionResponse(BaseModel):
    id: UUID
    question_text: str


class SessionResponse(BaseModel):
    session_id: UUID
    article_id: UUID
    stage: str
    mental_map: dict[str, str]
    recall_questions: list[RecallQuestionResponse]
