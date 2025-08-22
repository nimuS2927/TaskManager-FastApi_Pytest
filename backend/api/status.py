from typing import List, Optional
from fastapi import Depends, HTTPException, Path, Response, APIRouter

from backend.repositories import StatusRepo
from backend.utils.status_descriptons import StatusDescriptions
from shared.config import settings
from backend.dependencies import (
    ScopedSessionDep,
    get_status_by_id,
    get_status_by_label,
    get_all_statuses,
)
from backend.models import TaskStatus
from backend.schemas import (
    STaskStatusAddOrUpdate,
    STaskStatusPartialUpdate,
    STaskStatusResponse,
    STaskStatusListResponse,
)
from shared.error_handler import get_responses, handle_repo_errors

api = settings.api.backend.statuses
router = APIRouter(tags=["Statuses"])


@router.get(
    api.get_by_label,
    response_model=STaskStatusResponse,
    status_code=200,
    responses=get_responses([422]),
    summary="Получение статуса задачи по метке (label)",
    description=StatusDescriptions.get_by_label(),
)
async def get_status_by_label_handler(
    status: TaskStatus = Depends(get_status_by_label),
) -> STaskStatusResponse:
    """
    Получение статуса задачи по его уникальной метке (label).

    :param status: ORM-модель статуса (подставляется зависимостью).
    :return: Схема ответа с данными статуса.
    :raise HTTPException: 404, если статус не найден.
    """
    if not status:
        raise HTTPException(status_code=404, detail="Статус не найден")
    return STaskStatusResponse.model_validate(status)


@router.get(
    api.get_by_id,
    response_model=STaskStatusResponse,
    status_code=200,
    responses=get_responses([404, 422]),
    summary="Получение статуса задачи по ID",
    description=StatusDescriptions.get_by_id(),
)
async def get_status_by_id_handler(
    status: Optional[TaskStatus] = Depends(get_status_by_id),
) -> STaskStatusResponse:
    """
    Получение статуса задачи по ID.

    :param status: ORM-модель статуса (подставляется зависимостью).
    :return: Схема ответа с данными статуса.
    :raise HTTPException: 404, если статус не найден.
    """
    if not status:
        raise HTTPException(status_code=404, detail="Статус не найден")
    return STaskStatusResponse.model_validate(status)


@router.get(
    api.get_all,
    response_model=STaskStatusListResponse,
    status_code=200,
    responses=get_responses([422]),
    summary="Получение списка всех статусов задач",
    description=StatusDescriptions.get_all(),
)
async def get_all_statuses_handler(
    statuses: List[TaskStatus] = Depends(get_all_statuses),
) -> STaskStatusListResponse:
    """
    Получение списка всех статусов задач.

    :param statuses: Список ORM-моделей статусов (подставляется зависимостью).
    :return: Список статусов в формате схемы ответа.
    """
    return STaskStatusListResponse(
        data=[STaskStatusResponse.model_validate(s) for s in statuses]
    )


@router.post(
    api.post,
    response_model=STaskStatusResponse,
    status_code=200,
    responses=get_responses([400, 409, 422, 503]),
    summary="Создание нового статуса задачи",
    description=StatusDescriptions.post(),
)
async def post_status(
    status_schema: STaskStatusAddOrUpdate,
    session: ScopedSessionDep,
) -> STaskStatusResponse:
    """
    Создание нового статуса задачи.

    :param status_schema: Схема с данными для создания статуса.
    :param session: Асинхронная сессия БД.
    :return: Созданный статус в формате схемы ответа.
    :raise HTTPException: 400, 409, 422, 503 — ошибки при сохранении в БД.
    """
    try:
        status: Optional[TaskStatus] = await StatusRepo.add_status(
            status_schema=status_schema, session=session
        )

        return STaskStatusResponse.model_validate(status)
    except Exception as e:
        handle_repo_errors(e)


@router.patch(
    api.patch,
    response_model=STaskStatusResponse,
    status_code=200,
    responses=get_responses([400, 404, 409, 422, 503]),
    summary="Частичное обновление статуса задачи",
    description=StatusDescriptions.patch(),
)
async def patch_status(
    status_schema: STaskStatusPartialUpdate,
    session: ScopedSessionDep,
    pk: int = Path(..., description="TaskStatus ID"),
) -> STaskStatusResponse:
    """
    Частичное обновление статуса задачи по ID.

    :param pk: Первичный ключ статуса (ID).
    :param status_schema: Схема с обновляемыми полями.
    :param session: Асинхронная сессия БД.
    :return: Обновленный статус в формате схемы ответа.
    :raise HTTPException: 404, если статус не найден.
    """
    try:
        status = await StatusRepo.update_status(
            pk=pk,
            status_schema=status_schema,
            session=session,
        )

        if not status:
            raise HTTPException(status_code=404, detail="Статус не найден")

        return STaskStatusResponse.model_validate(status)
    except Exception as e:
        handle_repo_errors(e)


@router.delete(
    api.delete,
    status_code=204,
    summary="Удаление статуса задачи",
    description=StatusDescriptions.delete(),
)
async def delete_status(
    session: ScopedSessionDep,
    pk: int = Path(..., description="TaskStatus ID"),
) -> Response:
    """
    Удаление статуса задачи по ID.

    :param pk: Первичный ключ статуса (ID).
    :param session: Асинхронная сессия БД.
    :return: HTTP-ответ со статусом 204 (без содержимого).
    """
    await StatusRepo.delete_status(pk=pk, session=session)
    return Response(status_code=204)
