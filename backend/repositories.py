from typing import List, Optional
from uuid import UUID

from backend.schemas import (
    STaskAddOrUpdate,
    STaskPartialUpdate,
    STaskStatusAddOrUpdate,
    STaskStatusPartialUpdate,
)
from shared.repo_mixins import RepoMixins
from backend.models import Task, TaskStatus
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


class TaskRepo(RepoMixins):
    _model = Task

    @classmethod
    async def get_by_uuid(
        cls,
        uuid: UUID,
        session: AsyncSession,
    ) -> Optional[Task]:
        """
        Получение задачи по UUID.

        :param uuid: Уникальный идентификатор задачи.
        :param session: Асинхронная сессия SQLAlchemy.
        :return: ORM-модель задачи или None, если задача не найдена.
        """
        return await cls._get_obj_by_id(
            pk=uuid,
            session=session,
        )

    @classmethod
    async def get_list_by_status_label(
        cls,
        status_label: str,
        session: AsyncSession,
    ) -> List[Task]:
        """
        Получение списка задач по метке статуса.

        :param status_label: Уникальная метка статуса.
        :param session: Асинхронная сессия SQLAlchemy.
        :return: Список ORM-моделей задач.
        """
        return await cls._get_by_filters(
            filters=(TaskStatus.label, status_label),
            options=[selectinload(Task.status)],
            session=session,
            many=True,
        )

    @classmethod
    async def get_all(
        cls,
        session: AsyncSession,
    ) -> List[Task]:
        """
        Получение всех задач.

        :param session: Асинхронная сессия SQLAlchemy.
        :return: Список всех задач.
        """
        return await cls._get_by_filters(
            session=session,
            many=True,
        )

    @classmethod
    async def add_task(
        cls,
        task_schema: STaskAddOrUpdate,
        session: AsyncSession,
        commit: bool = True,
    ) -> Task:
        """
        Добавление новой задачи.

        :param task_schema: Схема с данными для задачи.
        :param session: Асинхронная сессия SQLAlchemy.
        :param commit: Выполнить commit (по умолчанию True).
        :return: Созданная задача.
        """
        return await cls._add_obj(
            schema=task_schema,
            session=session,
            commit=commit,
        )

    @classmethod
    async def update_task(
        cls,
        uuid: UUID,
        task_schema: STaskAddOrUpdate | STaskPartialUpdate,
        session: AsyncSession,
        commit: bool = True,
    ) -> Optional[Task]:
        """
        Обновление задачи по UUID.

        :param uuid: Уникальный идентификатор задачи.
        :param task_schema: Схема с обновляемыми данными.
        :param session: Асинхронная сессия SQLAlchemy.
        :param commit: Выполнить commit (по умолчанию True).
        :return: Обновленная задача или None, если задача не найдена.
        """
        task: Task = await cls.get_by_uuid(
            uuid=uuid,
            session=session,
        )
        if not task:
            return None

        return await cls._update_obj(
            obj=task,
            schema=task_schema,
            session=session,
            commit=commit,
        )

    @classmethod
    async def delete_task(
        cls,
        uuid: UUID,
        session: AsyncSession,
        commit: bool = True,
    ) -> None:
        """
        Удаление задачи по UUID.

        :param uuid: Уникальный идентификатор задачи.
        :param session: Асинхронная сессия SQLAlchemy.
        :param commit: Выполнить commit (по умолчанию True).
        """
        await cls._delete_by_id(
            pk=uuid,
            session=session,
            commit=commit,
        )


class StatusRepo(RepoMixins):
    _model = TaskStatus

    @classmethod
    async def get_by_id(
        cls,
        pk: int,
        session: AsyncSession,
    ) -> Optional[TaskStatus]:
        """
        Получение статуса по ID.

        :param pk: Первичный ключ статуса.
        :param session: Асинхронная сессия SQLAlchemy.
        :return: ORM-модель статуса или None, если статус не найден.
        """
        return await cls._get_obj_by_id(
            pk=pk,
            session=session,
        )

    @classmethod
    async def get_by_label(
        cls,
        label: str,
        session: AsyncSession,
    ) -> TaskStatus:
        """
        Получение статуса по его метке (label).

        :param label: Уникальная метка статуса.
        :param session: Асинхронная сессия SQLAlchemy.
        :return: Статус задачи.
        """
        return await cls._get_by_filters(
            filters=(TaskStatus.label, label),
            session=session,
        )

    @classmethod
    async def get_all(
        cls,
        session: AsyncSession,
    ) -> List[TaskStatus]:
        """
        Получение всех статусов задач.

        :param session: Асинхронная сессия SQLAlchemy.
        :return: Список всех статусов задач.
        """
        return await cls._get_by_filters(
            session=session,
            many=True,
        )

    @classmethod
    async def add_status(
        cls,
        status_schema: STaskStatusAddOrUpdate,
        session: AsyncSession,
        commit: bool = True,
    ) -> TaskStatus:
        """
        Добавление нового статуса.

        :param status_schema: Схема с данными для статуса.
        :param session: Асинхронная сессия SQLAlchemy.
        :param commit: Выполнить commit (по умолчанию True).
        :return: Созданный статус задачи.
        """
        return await cls._add_obj(
            schema=status_schema,
            session=session,
            commit=commit,
        )

    @classmethod
    async def update_status(
        cls,
        pk: int,
        status_schema: STaskStatusAddOrUpdate | STaskStatusPartialUpdate,
        session: AsyncSession,
        commit: bool = True,
    ) -> Optional[TaskStatus]:
        """
        Обновление статуса по ID.

        :param pk: Первичный ключ статуса.
        :param status_schema: Схема с обновляемыми данными.
        :param session: Асинхронная сессия SQLAlchemy.
        :param commit: Выполнить commit (по умолчанию True).
        :return: Обновленный статус или None, если статус не найден.
        """
        status: TaskStatus = await cls.get_by_id(
            pk=pk,
            session=session,
        )
        if not status:
            return None

        return await cls._update_obj(
            obj=status,
            schema=status_schema,
            session=session,
            commit=commit,
        )

    @classmethod
    async def delete_status(
        cls,
        pk: int,
        session: AsyncSession,
        commit: bool = True,
    ) -> None:
        """
        Удаление статуса по ID.

        :param pk: Первичный ключ статуса.
        :param session: Асинхронная сессия SQLAlchemy.
        :param commit: Выполнить commit (по умолчанию True).
        """
        await cls._delete_by_id(
            pk=pk,
            session=session,
            commit=commit,
        )
