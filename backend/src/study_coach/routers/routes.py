from fastapi import APIRouter

from .article_library import router as articles_router
from .study_sessions import router as sessions_router

router = APIRouter()
router.include_router(articles_router)
router.include_router(sessions_router)
