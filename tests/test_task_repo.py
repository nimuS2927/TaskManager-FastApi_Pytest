import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from backend.repositories import TaskRepo
from backend.models import Task, TaskStatus
from backend.schemas import STaskAddOrUpdate, STaskPartialUpdate


@pytest.mark.asyncio
class TestTaskRepo:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.session = AsyncMock()
        self.task_id = uuid4()
        self.status = TaskStatus(id=1, label="created")
        self.task = Task(
            id=self.task_id, title="Test task", description="Desc", status_id=1, status=self.status
        )
        self.add_schema = STaskAddOrUpdate(
            title="New Task", description="Some desc", status_id=1
        )
        self.update_schema = STaskPartialUpdate(title="Updated Task")

    async def test_add_task(self):
        task = await TaskRepo.add_task(self.add_schema, self.session)

        assert isinstance(task, Task)
        assert task.title == "New Task"
        assert task.status_id == 1

    async def test_get_by_uuid_found(self, monkeypatch):
        async def mock_get_obj_by_id(pk, session):
            return self.task

        monkeypatch.setattr(TaskRepo, "_get_obj_by_id", mock_get_obj_by_id)

        result = await TaskRepo.get_by_uuid(self.task_id, self.session)
        assert result == self.task

    async def test_get_by_uuid_not_found(self, monkeypatch):
        async def mock_get_obj_by_id(pk, session):
            return None

        monkeypatch.setattr(TaskRepo, "_get_obj_by_id", mock_get_obj_by_id)

        result = await TaskRepo.get_by_uuid(uuid4(), self.session)
        assert result is None

    async def test_get_list_by_status_label_found(self, monkeypatch):
        async def mock_get_by_filters(filters, session, options, many):
            return [self.task]

        monkeypatch.setattr(TaskRepo, "_get_by_filters", mock_get_by_filters)

        result = await TaskRepo.get_list_by_status_label(self.status.label, self.session)
        assert result == [self.task]
        assert result[0].status.label == self.status.label

    async def test_get_list_by_status_label_not_found(self, monkeypatch):
        async def mock_get_by_filters(filters, session, options, many):
            return []

        monkeypatch.setattr(TaskRepo, "_get_by_filters", mock_get_by_filters)

        result = await TaskRepo.get_list_by_status_label(self.status.label, self.session)
        assert result == []

    async def test_get_all_found(self, monkeypatch):
        async def mock_get_by_filters(session, many):
            return [self.task]

        monkeypatch.setattr(TaskRepo, "_get_by_filters", mock_get_by_filters)

        result = await TaskRepo.get_all(self.session)
        assert result == [self.task]

    async def test_get_all_not_found(self, monkeypatch):
        async def mock_get_by_filters(session, many):
            return []

        monkeypatch.setattr(TaskRepo, "_get_by_filters", mock_get_by_filters)

        result = await TaskRepo.get_all(self.session)
        assert result == []

    async def test_update_task(self, monkeypatch):
        async def mock_get_by_uuid(uuid, session):
            return self.task

        async def mock_update_obj(obj, schema, session, commit):
            obj.title = schema.title
            return obj

        monkeypatch.setattr(TaskRepo, "get_by_uuid", mock_get_by_uuid)
        monkeypatch.setattr(TaskRepo, "_update_obj", mock_update_obj)

        updated = await TaskRepo.update_task(
            self.task_id, self.update_schema, self.session
        )
        assert updated.title == "Updated Task"

    async def test_delete_task(self, monkeypatch):
        async def mock_delete_by_id(pk, session, commit):
            return None

        monkeypatch.setattr(TaskRepo, "_delete_by_id", mock_delete_by_id)

        result = await TaskRepo.delete_task(self.task_id, self.session)
        assert result is None
