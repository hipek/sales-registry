from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.schemas.transaction import TransactionCreate
from app.services.transaction import TransactionService
from app.utils.date import get_current_quarter, get_quarter_date_range


def _quarter_start() -> date:
    year, quarter = get_current_quarter()
    start, _ = get_quarter_date_range(year, quarter)
    return start


def test_get_current_limit_no_transactions(client: TestClient, db_session):
    resp = client.get("/api/limits/current")
    assert resp.status_code == 200
    data = resp.json()
    assert data["limit"] == 10813.50
    assert data["used"] == 0.0
    assert data["remaining"] == 10813.50
    assert data["is_exceeded"] is False
    assert data["year"] is not None
    assert data["quarter"] is not None


def test_get_current_limit_with_usage(client: TestClient, db_session):
    svc = TransactionService()
    q_start = _quarter_start()
    svc.create(db_session, TransactionCreate(date=q_start, description="Sale 1", amount=1000.0))
    svc.create(
        db_session,
        TransactionCreate(date=q_start + timedelta(days=14), description="Sale 2", amount=500.50),
    )

    resp = client.get("/api/limits/current")
    assert resp.status_code == 200
    data = resp.json()
    assert data["used"] == 1500.50
    assert data["remaining"] == 9313.0
    assert data["is_exceeded"] is False


def test_get_current_limit_exceeded(client: TestClient, db_session):
    svc = TransactionService()
    svc.create(db_session, TransactionCreate(date=_quarter_start(), description="Big sale", amount=12000.0))

    resp = client.get("/api/limits/current")
    assert resp.status_code == 200
    data = resp.json()
    assert data["used"] == 12000.0
    assert data["remaining"] == 0.0
    assert data["is_exceeded"] is True
