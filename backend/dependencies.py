from typing import Annotated, Optional, List
from uuid import UUID
from fastapi import Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.db_sessions import db_backend_helper
from backend.models import Task, TaskStatus
from backend.repositories import TaskRepo, StatusRepo

ScopedSessionDep = Annotated[
    AsyncSession, Depends(db_backend_helper.scoped_session_dependency)
]
SessionDep = Annotated[AsyncSession, Depends(db_backend_helper.session_dependency)]


async def get_task_by_uuid(
    session: ScopedSessionDep,
    uuid: UUID = Path(..., description="Уникальный идентификатор задачи (UUID)"),
) -> Optional[Task]:
    """
    Получение задачи по UUID.

    :param session: Асинхронная сессия SQLAlchemy.
    :param uuid: Уникальный идентификатор задачи.
    :return: ORM-модель задачи или None, если задача не найдена.
    """
    return await TaskRepo.get_by_uuid(session=session, uuid=uuid)


async def get_tasks_by_status_label(
    session: ScopedSessionDep,
    status_label: str = Path(..., description="Статус"),
) -> List[Task]:
    """
    Получение списка задач по статусу.

    :param session: Асинхронная сессия SQLAlchemy.
    :param status_label: Метка статуса задачи.
    :return: Список ORM-моделей задач с данным статусом.
    """
    return await TaskRepo.get_list_by_status_label(
        status_label=status_label, session=session
    )


async def get_all_tasks(
    session: ScopedSessionDep,
) -> List[Task]:
    """
    Получение всех задач.

    :param session: Асинхронная сессия SQLAlchemy.
    :return: Список всех ORM-моделей задач.
    """
    return await TaskRepo.get_all(session=session)


async def get_status_by_id(
    session: ScopedSessionDep,
    pk: int = Path(..., description="TaskStatus ID"),
) -> TaskStatus:
    """
    Получение статуса задачи по ID.

    :param session: Асинхронная сессия SQLAlchemy.
    :param pk: Первичный ключ статуса.
    :return: ORM-модель статуса или None, если статус не найден.
    """
    return await StatusRepo.get_by_id(pk=pk, session=session)


async def get_status_by_label(
    session: ScopedSessionDep,
    label: str = Query(..., description="TaskStatus label"),
) -> TaskStatus:
    """
    Получение статуса задачи по его метке (label).

    :param session: Асинхронная сессия SQLAlchemy.
    :param label: Метка статуса задачи.
    :return: ORM-модель статуса или None, если статус не найден.
    """
    return await StatusRepo.get_by_label(label=label, session=session)


async def get_all_statuses(
    session: ScopedSessionDep,
) -> List[TaskStatus]:
    """
    Получение всех статусов задач.

    :param session: Асинхронная сессия SQLAlchemy.
    :return: Список ORM-моделей статусов.
    """
    return await StatusRepo.get_all(session=session)
