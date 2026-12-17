from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Role, Specialty, User, VisitReason
from app.security import hash_password
from app.services.days import local_today

PASSWORD = "Test1234!"


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        for email, role in [
            ("doctor@test.dz", Role.DOCTOR),
            ("other@test.dz", Role.DOCTOR),
            ("secretary@test.dz", Role.SECRETARY),
        ]:
            db.add(
                User(
                    name=email.split("@")[0],
                    email=email,
                    role=role,
                    password_hash=hash_password(PASSWORD),
                )
            )
        general = Specialty(name="General medicine")
        db.add_all(
            [
                VisitReason(specialty=general, label="Check-up", duration_minutes=10),
                VisitReason(
                    specialty=general,
                    label="Emergency",
                    duration_minutes=15,
                    is_priority=True,
                ),
            ]
        )
        db.commit()

    def override():
        with Session(engine, expire_on_commit=False) as db:
            yield db

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def auth(response):
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def login(client, who):
    body = {"email": f"{who}@test.dz", "password": PASSWORD}
    return auth(client.post("/auth/login", json=body))


def register(client, who):
    body = {"name": who, "email": f"{who}@test.dz", "password": PASSWORD}
    return auth(client.post("/auth/register", json=body))


def open_day(client, staff):
    doctor_id = client.get("/auth/doctors", headers=staff).json()[0]["id"]
    body = {
        "doctor_id": doctor_id,
        "date": local_today().isoformat(),
        "start_time": "09:00",
    }
    response = client.post("/days", json=body, headers=staff)
    assert response.status_code == 201
    return response.json()["id"]


def test_full_queue_cycle(client):
    secretary = login(client, "secretary")
    day = open_day(client, secretary)
    patient = register(client, "amel")

    first = client.post(f"/days/{day}/tickets", json={"reason_id": 1}, headers=patient)
    assert first.status_code == 201
    assert first.json()["number"] == 1
    again = client.post(f"/days/{day}/tickets", json={"reason_id": 1}, headers=patient)
    assert again.status_code == 409

    urgent = client.post(
        f"/days/{day}/tickets",
        json={"reason_id": 2, "patient_name": "Walk in"},
        headers=secretary,
    ).json()
    assert urgent["position"] == 1

    called = client.post(f"/days/{day}/call-next", headers=secretary).json()
    assert called["id"] == urgent["id"]
    assert client.post(f"/days/{day}/call-next", headers=secretary).status_code == 409

    url = f"/tickets/{urgent['id']}/status"
    skip = client.patch(url, json={"status": "TERMINE"}, headers=secretary)
    assert skip.status_code == 409
    for status in ("EN_CONSULTATION", "TERMINE"):
        response = client.patch(url, json={"status": status}, headers=secretary)
        assert response.json()["status"] == status


def test_access_control_and_ownership(client):
    secretary = login(client, "secretary")
    day = open_day(client, secretary)  # belongs to "doctor"
    amel, karim = register(client, "amel"), register(client, "karim")
    ticket = client.post(
        f"/days/{day}/tickets", json={"reason_id": 1}, headers=amel
    ).json()

    assert client.get(f"/days/{day}/tickets").status_code == 401
    assert client.get(f"/days/{day}/tickets", headers=amel).status_code == 403
    assert client.get(f"/tickets/{ticket['id']}", headers=amel).status_code == 200
    assert client.get(f"/tickets/{ticket['id']}", headers=karim).status_code == 404
    assert client.get("/tickets/mine", headers=karim).json() == []
    other = login(client, "other")
    assert client.post(f"/days/{day}/call-next", headers=other).status_code == 403
    emergency = client.post(f"/days/{day}/tickets", json={"reason_id": 2}, headers=karim)
    assert emergency.status_code == 403


def test_past_days_have_no_estimate_and_huge_ids_are_rejected(client, monkeypatch):
    secretary = login(client, "secretary")
    day = open_day(client, secretary)
    amel = register(client, "amel")
    client.post(f"/days/{day}/tickets", json={"reason_id": 1}, headers=amel)

    tomorrow = local_today() + timedelta(days=1)
    monkeypatch.setattr("app.services.days.local_today", lambda: tomorrow)
    mine = client.get("/tickets/mine", headers=amel).json()
    assert mine[0]["estimated_time"] is None
    assert mine[0]["position"] is None

    huge = client.get("/tickets/99999999999", headers=amel)
    assert huge.status_code == 422
