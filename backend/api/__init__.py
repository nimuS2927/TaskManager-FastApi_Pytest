from fastapi import APIRouter
from shared.config import settings
from backend.api.status import router as status_roter
from backend.api.task import router as task_router

router = APIRouter(prefix=settings.api.backend.prefix)

router.include_router(status_roter)
router.include_router(task_router)
