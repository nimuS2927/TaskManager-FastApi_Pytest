import pytest
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from backend.dependencies import (
    get_task_by_uuid,
    get_tasks_by_status_label,
    get_all_tasks,
    get_status_by_id,
    get_status_by_label,
    get_all_statuses,
)
from backend.models import Task, TaskStatus


@pytest.mark.asyncio
class TestDependencies:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.session = AsyncMock()
        self.task_id = uuid4()
        self.task = Task(id=self.task_id, title="Test task", description="desc", status_id=1)
        self.status = TaskStatus(id=1, label="in_progress")

    async def test_get_task_by_uuid(self):
        with patch("backend.dependencies.TaskRepo.get_by_uuid", new_callable=AsyncMock) as mock_repo:
            mock_repo.return_value = self.task

            result = await get_task_by_uuid(session=self.session, uuid=self.task_id)

            assert result == self.task
            mock_repo.assert_awaited_once_with(session=self.session, uuid=self.task_id)

    async def test_get_tasks_by_status_label(self):
        with patch("backend.dependencies.TaskRepo.get_list_by_status_label", new_callable=AsyncMock) as mock_repo:
            mock_repo.return_value = [self.task]

            result = await get_tasks_by_status_label(session=self.session, status_label="in_progress")

            assert result == [self.task]
            mock_repo.assert_awaited_once_with(status_label="in_progress", session=self.session)

    async def test_get_all_tasks(self):
        with patch("backend.dependencies.TaskRepo.get_all", new_callable=AsyncMock) as mock_repo:
            mock_repo.return_value = [self.task]

            result = await get_all_tasks(session=self.session)

            assert result == [self.task]
            mock_repo.assert_awaited_once_with(session=self.session)

    async def test_get_status_by_id(self):
        with patch("backend.dependencies.StatusRepo.get_by_id", new_callable=AsyncMock) as mock_repo:
            mock_repo.return_value = self.status

            result = await get_status_by_id(session=self.session, pk=1)

            assert result == self.status
            mock_repo.assert_awaited_once_with(pk=1, session=self.session)

    async def test_get_status_by_label(self):
        with patch("backend.dependencies.StatusRepo.get_by_label", new_callable=AsyncMock) as mock_repo:
            mock_repo.return_value = self.status

            result = await get_status_by_label(session=self.session, label="in_progress")

            assert result == self.status
            mock_repo.assert_awaited_once_with(label="in_progress", session=self.session)

    async def test_get_all_statuses(self):
        with patch("backend.dependencies.StatusRepo.get_all", new_callable=AsyncMock) as mock_repo:
            mock_repo.return_value = [self.status]

            result = await get_all_statuses(session=self.session)

            assert result == [self.status]
            mock_repo.assert_awaited_once_with(session=self.session)
