from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.main import app

BASE = "/api/client"


def valid_payload(**overrides):
    data = {
        "name": "Alice Smith",
        "phone": 5551234,
        "business": "Acme Corp",
        "meeting_date": "2024-05-01T10:30:00+00:00",
    }
    data.update(overrides)
    return data


def parse_dt(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def test_crud_flow():
    with TestClient(app) as tc:
        created_id = None
        try:
            resp = tc.post(BASE, json=valid_payload(name="  Alice Smith  "))
            assert resp.status_code == 201, resp.text
            body = resp.json()
            created_id = body["id"]
            assert isinstance(created_id, int)
            assert body["name"] == "Alice Smith"
            assert body["phone"] == 5551234
            assert body["business"] == "Acme Corp"
            assert parse_dt(body["meeting_date"]) == datetime(2024, 5, 1, 10, 30, tzinfo=timezone.utc)

            resp = tc.get(f"{BASE}/{created_id}")
            assert resp.status_code == 200
            assert resp.json()["id"] == created_id

            resp = tc.get(BASE)
            assert resp.status_code == 200
            assert any(item["id"] == created_id for item in resp.json())

            updated = valid_payload(
                name="Bob Jones",
                phone=7778888,
                business="Globex",
                meeting_date="2024-06-02T08:00:00+02:00",
            )
            resp = tc.put(f"{BASE}/{created_id}", json=updated)
            assert resp.status_code == 200, resp.text
            body = resp.json()
            assert body["id"] == created_id
            assert body["name"] == "Bob Jones"
            assert body["phone"] == 7778888
            assert body["business"] == "Globex"
            assert parse_dt(body["meeting_date"]) == datetime(2024, 6, 2, 6, 0, tzinfo=timezone.utc)

            resp = tc.put(f"{BASE}/{created_id}", json={"name": "Only name"})
            assert resp.status_code == 422

            resp = tc.delete(f"{BASE}/{created_id}")
            assert resp.status_code == 204
            assert resp.content == b""

            resp = tc.get(f"{BASE}/{created_id}")
            assert resp.status_code == 404
            resp = tc.put(f"{BASE}/{created_id}", json=valid_payload())
            assert resp.status_code == 404
            resp = tc.delete(f"{BASE}/{created_id}")
            assert resp.status_code == 404
            created_id = None
        finally:
            if created_id is not None:
                tc.delete(f"{BASE}/{created_id}")


def test_validation_errors():
    with TestClient(app) as tc:
        invalid_payloads = [
            {k: v for k, v in valid_payload().items() if k != "name"},
            valid_payload(name="   "),
            valid_payload(name="x" * 256),
            valid_payload(name=None),
            valid_payload(phone=True),
            valid_payload(phone="abc"),
            valid_payload(phone=-1),
            valid_payload(phone=2147483648),
            valid_payload(meeting_date="2024-05-01T10:30:00"),
            valid_payload(meeting_date=None),
            valid_payload(extra_field="nope"),
        ]
        for payload in invalid_payloads:
            resp = tc.post(BASE, json=payload)
            assert resp.status_code == 422, payload
