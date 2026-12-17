import time

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.config import Config
from app.db.repository import Repository
from app.main import create_app

TOKEN = "token-de-prueba-123456"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


@pytest.fixture
def client(tmp_path):
    config = Config(
        _env_file=None,
        api_token=TOKEN,
        sensor="mock",
        db_path=str(tmp_path / "test.db"),
        sample_interval_s=0.001,
        ntfy_topic="",
    )
    with TestClient(create_app(config)) as client:
        yield client


@pytest.mark.parametrize("path", ["/status", "/events", "/settings"])
def test_requires_token(client, path):
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"Authorization": "Bearer malo"}).status_code == 401
    assert client.get(path, headers=AUTH).status_code == 200


def test_mock_sensor_produces_events(client):
    deadline = time.monotonic() + 5
    events = []
    while not events and time.monotonic() < deadline:
        time.sleep(0.05)
        events = client.get("/events", headers=AUTH).json()
    assert events and events[0]["distance_cm"] < 100


def test_settings_are_saved_and_validated(client):
    new = {"threshold_cm": 45, "cooldown_s": 10, "notifications_enabled": False}
    assert client.put("/settings", json=new, headers=AUTH).status_code == 200
    assert client.get("/settings", headers=AUTH).json() == new
    bad = {**new, "threshold_cm": 1}
    assert client.put("/settings", json=bad, headers=AUTH).status_code == 422


def test_websocket_with_token(client):
    with client.websocket_connect("/ws") as socket:
        socket.send_json({"type": "auth", "token": TOKEN})
        assert socket.receive_json()["type"] == "status"


@pytest.mark.parametrize("first", [{"type": "auth", "token": "malo"}, {"type": "auth"}, []])
def test_websocket_rejects_bad_auth(client, first):
    with client.websocket_connect("/ws") as socket:
        socket.send_json(first)
        with pytest.raises(WebSocketDisconnect) as error:
            socket.receive_json()
    assert error.value.code == 4401


def test_repository_rotates_and_paginates(tmp_path):
    repository = Repository(str(tmp_path / "r.db"), max_events=3)
    for distance in range(5):
        repository.add_event(distance, 150)
    assert [e.id for e in repository.list_events()] == [5, 4, 3]
    assert [e.id for e in repository.list_events(before_id=5)] == [4, 3]
