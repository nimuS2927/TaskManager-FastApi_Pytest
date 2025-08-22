from typing import List, Optional
from uuid import UUID

from fastapi import Depends, HTTPException, Path, Response, APIRouter

from backend.utils.task_description import TaskDescriptions
from backend.repositories import TaskRepo
from shared.config import settings
from backend.dependencies import (
    ScopedSessionDep,
    get_task_by_uuid,
    get_tasks_by_status_label,
    get_all_tasks,
)
from backend.models import Task
from backend.schemas import (
    STaskAddOrUpdate,
    STaskPartialUpdate,
    STaskResponse,
    STaskListResponse,
)
from shared.error_handler import get_responses, handle_repo_errors

api = settings.api.backend.tasks
router = APIRouter(tags=["Tasks"])


@router.get(
    api.get_list_by_status_label,
    response_model=STaskListResponse,
    status_code=200,
    responses=get_responses([422]),
    summary="Получение списка задач по статусу",
    description=TaskDescriptions.get_tasks_by_status_label(),
)
async def get_tasks_by_status_label_handler(
    tasks: List[Task] = Depends(get_tasks_by_status_label),
) -> STaskListResponse:
    """
    Получение списка задач по статусу.

    :param tasks: Список ORM-моделей задач (подставляется зависимостью).
    :return: Список задач в формате схемы ответа.
    """
    return STaskListResponse(
        data=[STaskResponse.model_validate(task) for task in tasks]
    )


@router.get(
    api.get_by_uuid,
    response_model=STaskResponse,
    status_code=200,
    responses=get_responses([404, 422]),
    summary="Получение задачи по UUID",
    description=TaskDescriptions.get_task_by_uuid(),
)
async def get_task_by_uuid_handler(
    task: Optional[Task] = Depends(get_task_by_uuid),
) -> STaskResponse:
    """
    Получение задачи по UUID.

    :param task: ORM-модель задачи (подставляется зависимостью).
    :return: Схема ответа с данными задачи.
    :raise HTTPException: 404, если задача не найдена.
    """
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return STaskResponse.model_validate(task)


@router.get(
    api.get_all,
    response_model=STaskListResponse,
    status_code=200,
    responses=get_responses([422]),
    summary="Получение всех задач",
    description=TaskDescriptions.get_all_tasks(),
)
async def get_all_tasks_handler(
    tasks: List[Task] = Depends(get_all_tasks),
) -> STaskListResponse:
    """
    Получение всех задач.

    :param tasks: Список всех ORM-моделей задач (подставляется зависимостью).
    :return: Список задач в формате схемы ответа.
    """
    return STaskListResponse(
        data=[STaskResponse.model_validate(task) for task in tasks]
    )


@router.post(
    api.post,
    response_model=STaskResponse,
    status_code=201,
    responses=get_responses([400, 404, 409, 422, 503]),
    summary="Создание новой задачи",
    description=TaskDescriptions.post_task(),
)
async def post_task(
    task_schema: STaskAddOrUpdate,
    session: ScopedSessionDep,
) -> STaskResponse:
    """
    Создание новой задачи.

    :param task_schema: Схема с данными для создания задачи.
    :param session: Асинхронная сессия БД.
    :return: Созданная задача в формате схемы ответа.
    :raise HTTPException: 400, 404, 409, 422, 503 — ошибки при сохранении в БД.
    """
    try:
        task: Optional[Task] = await TaskRepo.add_task(
            task_schema=task_schema, session=session
        )

        return STaskResponse.model_validate(task)
    except Exception as e:
        handle_repo_errors(e)


@router.patch(
    api.patch,
    response_model=STaskResponse,
    status_code=200,
    responses=get_responses([400, 404, 409, 422, 503]),
    summary="Частичное обновление задачи",
    description=TaskDescriptions.patch_task(),
)
async def patch_task(
    task_schema: STaskPartialUpdate,
    session: ScopedSessionDep,
    uuid: UUID = Path(..., description="Уникальный идентификатор задачи (UUID)"),
) -> STaskResponse:
    """
    Частичное обновление задачи по UUID.

    :param uuid: Уникальный идентификатор задачи.
    :param task_schema: Схема с обновляемыми полями.
    :param session: Асинхронная сессия БД.
    :return: Обновленная задача в формате схемы ответа.
    :raise HTTPException: 404, если задача не найдена.
    """
    try:
        task = await TaskRepo.update_task(
            uuid=uuid,
            task_schema=task_schema,
            session=session,
        )

        if not task:
            raise HTTPException(status_code=404, detail="Задача не найдена")

        return STaskResponse.model_validate(task)
    except Exception as e:
        handle_repo_errors(e)


@router.delete(
    api.delete,
    status_code=204,
    summary="Удаление задачи",
    description=TaskDescriptions.delete_task(),
)
async def delete_task(
    session: ScopedSessionDep,
    uuid: UUID = Path(..., description="Уникальный идентификатор задачи (UUID)"),
) -> Response:
    """
    Удаление задачи по UUID.

    :param uuid: Уникальный идентификатор задачи.
    :param session: Асинхронная сессия БД.
    :return: HTTP-ответ со статусом 204 (без содержимого).
    """
    await TaskRepo.delete_task(uuid=uuid, session=session)
    return Response(status_code=204)
