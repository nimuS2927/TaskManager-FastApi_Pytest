import pytest
from uuid import uuid4

from backend.models import Task, TaskStatus
from backend.schemas import STaskAddOrUpdate, STaskPartialUpdate, STaskStatusAddOrUpdate, STaskStatusPartialUpdate
from shared.config import settings
from main import app

api = settings.api.backend.tasks


@pytest.mark.asyncio
class TestTaskAPI:

    async def test_create_task(self, client, db_session, setup_status_and_task):
        status = setup_status_and_task["status"]

        result = await db_session.get(TaskStatus, 1)
        assert result is not None
        assert result.label == status.label

        payload = {
            "title": "New Test task",
            "description": "Some description",
            "status_id": 1
        }

        response = await client.post(api.post, json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == payload["title"]
        assert data["description"] == payload["description"]
        assert data["status_id"] == payload["status_id"]
        self.task_id = data["id"]

    async def test_get_task_by_uuid(self, client, db_session, setup_status_and_task):
        task = setup_status_and_task['task']

        response = await client.get(api.get_by_uuid.format(uuid=task.id))
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(task.id)
        assert data["title"] == task.title

    async def test_get_all_tasks(self, client, db_session, setup_status_and_task):
        task = setup_status_and_task['task']

        response = await client.get(api.get_all)
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
        assert data["data"][0]['id'] == str(task.id)
        assert any(t["id"] == str(task.id) for t in data["data"])

    async def test_get_tasks_by_status_label(self, client, db_session, setup_status_and_task):
        task = setup_status_and_task['task']
        status = setup_status_and_task["status"]

        response = await client.get(api.get_list_by_status_label.format(status_label=status.label))
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
        assert data["data"][0]['id'] == str(task.id)
        assert data["data"][0]['status_id'] == status.id

    async def test_patch_task(self, client, db_session, setup_status_and_task):
        status = setup_status_and_task["status"]

        result = await db_session.get(TaskStatus, 1)
        assert result is not None
        assert result.label == status.label

        payload = {
            "title": "Patch me",
            "description": "Some description",
            "status_id": status.id
        }
        created = await client.post(api.post, json=payload)
        task_id = created.json()["id"]

        update_payload = {"title": "Patched title"}
        response = await client.patch(api.patch.format(uuid=task_id), json=update_payload)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Patched title"

    async def test_delete_task(self, client, db_session, setup_status_and_task):
        status = setup_status_and_task["status"]

        result = await db_session.get(TaskStatus, 1)
        assert result is not None
        assert result.label == status.label

        payload = {
            "title": "Patch me",
            "description": "Some description",
            "status_id": status.id
        }
        created = await client.post(api.post, json=payload)
        task_id = created.json()["id"]

        response = await client.delete(api.delete.format(uuid=task_id))
        assert response.status_code == 204

        get_resp = await client.get(api.get_by_uuid.format(uuid=task_id))
        assert get_resp.status_code == 404
