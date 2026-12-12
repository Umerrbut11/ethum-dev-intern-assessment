import threading
import time

import httpx
import pytest
from fastapi.testclient import TestClient

import main


class FakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch):
    # every test gets its own empty database, tiny delays and no real HTTP calls
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(main, "BASE_DELAY", 0.001)
    monkeypatch.setattr(main, "POLL_SECONDS", 0.01)
    monkeypatch.setattr(main, "send", lambda event: FakeResponse(200))
    main.init_db()


def wait_until_done(event_id):
    # run the worker step ourselves until the event is no longer pending
    for _ in range(500):
        main.process_due_events()
        event = main.get_event(event_id)
        if event["status"] != "pending":
            return event
        time.sleep(0.002)
    raise AssertionError("event still pending")


EVENT = {"id": "evt_1", "type": "lead.created", "payload": {"name": "Ann"}}


# --- validation ---

def test_bad_bodies_get_422():
    with TestClient(main.app) as client:
        assert client.post("/events", json={"id": "evt_1", "payload": {}}).status_code == 422  # no type
        assert client.post("/events", json={**EVENT, "id": ""}).status_code == 422             # empty id
        assert client.post("/events", json={**EVENT, "id": "   "}).status_code == 422          # only spaces
        assert client.post("/events", json={**EVENT, "type": 5}).status_code == 422            # not a string
        assert client.post("/events", json={**EVENT, "payload": [1, 2]}).status_code == 422    # not an object
        assert client.post("/events", content="not json").status_code == 422


# --- endpoints ---

def test_post_get_and_stats():
    with TestClient(main.app) as client:
        response = client.post("/events", json=EVENT)
        assert response.status_code == 202
        assert response.json()["duplicate"] is False

        event = client.get("/events/evt_1").json()
        assert event["type"] == "lead.created" and event["payload"] == {"name": "Ann"}
        assert "status" in event and "attempts" in event

        assert client.get("/events/nope").status_code == 404
        stats = client.get("/stats").json()
        assert set(stats) == {"pending", "delivered", "failed"} and sum(stats.values()) == 1


def test_worker_started_with_app_delivers_event():
    with TestClient(main.app) as client:
        client.post("/events", json=EVENT)
        for _ in range(200):  # the background worker should deliver it on its own
            if client.get("/events/evt_1").json()["status"] == "delivered":
                break
            time.sleep(0.01)
        event = client.get("/events/evt_1").json()
        assert event["status"] == "delivered" and event["attempts"] == 1


# --- idempotency ---

def test_same_id_twice_is_a_duplicate():
    with TestClient(main.app) as client:
        assert client.post("/events", json=EVENT).json()["duplicate"] is False
        second = client.post("/events", json=EVENT)
        assert second.status_code == 200 and second.json()["duplicate"] is True
        assert sum(client.get("/stats").json().values()) == 1


def test_same_id_at_the_same_time_is_stored_once():
    results = []
    with TestClient(main.app) as client:
        barrier = threading.Barrier(10)  # all 10 threads send at the same moment

        def send_one():
            barrier.wait()
            results.append(client.post("/events", json=EVENT).json()["duplicate"])

        threads = [threading.Thread(target=send_one) for _ in range(10)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        assert sum(client.get("/stats").json().values()) == 1
    assert results.count(False) == 1 and results.count(True) == 9


# --- retries ---

def test_always_failing_is_failed_after_5_attempts(monkeypatch):
    calls = []

    def always_500(event):
        calls.append(1)
        return FakeResponse(500)

    monkeypatch.setattr(main, "send", always_500)
    main.save_event(main.Event(**EVENT))
    event = wait_until_done("evt_1")
    assert event["status"] == "failed"
    assert event["attempts"] == 5 and len(calls) == 5
    assert event["last_error"] == "HTTP 500"


def test_fail_then_succeed_is_delivered(monkeypatch):
    answers = [httpx.ConnectError("no network"), FakeResponse(503), FakeResponse(200)]

    def flaky(event):
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr(main, "send", flaky)
    main.save_event(main.Event(**EVENT))
    event = wait_until_done("evt_1")
    assert event["status"] == "delivered" and event["attempts"] == 3
    assert event["last_error"] is None


def test_backoff_grows_and_has_jitter(monkeypatch):
    monkeypatch.setattr(main, "BASE_DELAY", 1.0)
    assert 1 <= main.backoff(1) < 2   # 1s + up to 1s of jitter
    assert 8 <= main.backoff(4) < 9   # 8s + up to 1s of jitter


# --- restart ---

def test_pending_events_are_processed_after_restart():
    # save events while the app is NOT running (as if it crashed before forwarding them)
    main.save_event(main.Event(**EVENT))
    main.save_event(main.Event(**{**EVENT, "id": "evt_2"}))
    with TestClient(main.app) as client:  # "restart": the worker starts and finds them
        for _ in range(200):
            if client.get("/stats").json()["delivered"] == 2:
                break
            time.sleep(0.01)
        assert client.get("/stats").json() == {"pending": 0, "delivered": 2, "failed": 0}
