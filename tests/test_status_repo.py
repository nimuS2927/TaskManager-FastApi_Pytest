import pytest
from unittest.mock import AsyncMock

from backend.repositories import StatusRepo
from backend.models import TaskStatus
from backend.schemas import STaskStatusAddOrUpdate, STaskStatusPartialUpdate


@pytest.mark.asyncio
class TestStatusRepo:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.session = AsyncMock()
        self.status = TaskStatus(id=1, label="created")
        self.add_schema = STaskStatusAddOrUpdate(label="in_progress")
        self.update_schema = STaskStatusPartialUpdate(label="done")

    async def test_add_status(self):
        status = await StatusRepo.add_status(self.add_schema, self.session)

        assert isinstance(status, TaskStatus)
        assert status.label == "in_progress"

    async def test_get_by_id_found(self, monkeypatch):
        async def mock_get_obj_by_id(pk, session):
            return self.status

        monkeypatch.setattr(StatusRepo, "_get_obj_by_id", mock_get_obj_by_id)

        result = await StatusRepo.get_by_id(1, self.session)
        assert result == self.status

    async def test_get_by_id_not_found(self, monkeypatch):
        async def mock_get_obj_by_id(pk, session):
            return None

        monkeypatch.setattr(StatusRepo, "_get_obj_by_id", mock_get_obj_by_id)

        result = await StatusRepo.get_by_id(999, self.session)
        assert result is None

    async def test_get_by_label_found(self, monkeypatch):
        async def mock_get_by_filters(filters, session):
            return self.status

        monkeypatch.setattr(StatusRepo, "_get_by_filters", mock_get_by_filters)

        result = await StatusRepo.get_by_label(self.status.label, self.session)
        assert result == self.status

    async def test_get_by_label_not_found(self, monkeypatch):
        async def mock_get_by_filters(filters, session):
            return None

        monkeypatch.setattr(StatusRepo, "_get_by_filters", mock_get_by_filters)

        result = await StatusRepo.get_by_label(self.status.label, self.session)
        assert result is None

    async def test_get_all_found(self, monkeypatch):
        async def mock_get_by_filters(session, many):
            return [self.status]

        monkeypatch.setattr(StatusRepo, "_get_by_filters", mock_get_by_filters)

        result = await StatusRepo.get_all(self.session)
        assert result == [self.status]

    async def test_get_all_not_found(self, monkeypatch):
        async def mock_get_by_filters(session, many):
            return []

        monkeypatch.setattr(StatusRepo, "_get_by_filters", mock_get_by_filters)

        result = await StatusRepo.get_all(self.session)
        assert result == []

    async def test_update_status(self, monkeypatch):
        async def mock_get_by_id(pk, session):
            return self.status

        async def mock_update_obj(obj, schema, session, commit):
            obj.label = schema.label
            return obj

        monkeypatch.setattr(StatusRepo, "get_by_id", mock_get_by_id)
        monkeypatch.setattr(StatusRepo, "_update_obj", mock_update_obj)

        updated = await StatusRepo.update_status(1, self.update_schema, self.session)
        assert updated.label == "done"

    async def test_delete_status(self, monkeypatch):
        async def mock_delete_by_id(pk, session, commit):
            return None

        monkeypatch.setattr(StatusRepo, "_delete_by_id", mock_delete_by_id)

        result = await StatusRepo.delete_status(1, self.session)
        assert result is None
