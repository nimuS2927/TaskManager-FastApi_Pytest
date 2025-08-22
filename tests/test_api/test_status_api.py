import pytest
from backend.models import TaskStatus
from shared.config import settings

api = settings.api.backend.statuses


@pytest.mark.asyncio
class TestStatusAPI:

    async def test_create_status(self, client, db_session):
        payload = {"label": "in_progress"}

        response = await client.post(api.post, json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["label"] == payload["label"]

        status = await db_session.get(TaskStatus, data["id"])
        assert status is not None
        assert status.label == "in_progress"

    async def test_get_status_by_id(self, client, setup_status_and_task):
        status = setup_status_and_task["status"]

        response = await client.get(api.get_by_id.format(pk=status.id))
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == status.id
        assert data["label"] == status.label

    async def test_get_status_by_label(self, client, setup_status_and_task):
        status = setup_status_and_task["status"]

        response = await client.get(api.get_by_label, params={'label': status.label})
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == status.id
        assert data["label"] == status.label

    async def test_get_all_statuses(self, client, setup_status_and_task):
        status = setup_status_and_task["status"]

        response = await client.get(api.get_all)
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert any(s["id"] == status.id for s in data["data"])

    async def test_patch_status(self, client, db_session, setup_status_and_task):
        status = setup_status_and_task["status"]

        update_payload = {"label": "done"}
        response = await client.patch(api.patch.format(pk=status.id), json=update_payload)
        assert response.status_code == 200
        data = response.json()
        assert data["label"] == "done"

        updated = await db_session.get(TaskStatus, status.id)
        assert updated.label == "done"

    async def test_delete_status(self, client, db_session, setup_status_and_task):
        status = setup_status_and_task["status"]

        response = await client.delete(api.delete.format(pk=status.id))
        assert response.status_code == 204

        deleted = await db_session.get(TaskStatus, status.id)
        assert deleted is None
