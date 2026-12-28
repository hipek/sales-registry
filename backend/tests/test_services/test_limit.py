from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.schemas.transaction import TransactionCreate
from app.services.limit import LimitService
from app.services.transaction import TransactionService
from app.utils.date import get_current_quarter, get_quarter_date_range


def _quarter_start() -> date:
    year, quarter = get_current_quarter()
    start, _ = get_quarter_date_range(year, quarter)
    return start


def _create_txn(db: Session, offset_days: int, amount: float):
    svc = TransactionService()
    svc.create(
        db,
        TransactionCreate(
            date=_quarter_start() + timedelta(days=offset_days),
            description=f"Sale {amount}",
            amount=amount,
        ),
    )


def test_get_current_no_transactions(db_session: Session):
    svc = LimitService()
    result = svc.get_current(db_session, 10813.50)

    assert float(result.limit) == 10813.50
    assert float(result.used) == 0.0
    assert float(result.remaining) == 10813.50
    assert result.is_exceeded is False
    assert result.year is not None
    assert 1 <= result.quarter <= 4


def test_get_current_with_usage(db_session: Session):
    _create_txn(db_session, 0, 1000.0)
    _create_txn(db_session, 14, 500.50)
    _create_txn(db_session, 19, 200.0)

    svc = LimitService()
    result = svc.get_current(db_session, 10813.50)

    assert float(result.used) == 1700.50
    assert float(result.remaining) == 9113.0
    assert result.is_exceeded is False


def test_get_current_exceeded(db_session: Session):
    _create_txn(db_session, 0, 5000.0)
    _create_txn(db_session, 9, 6000.0)

    svc = LimitService()
    result = svc.get_current(db_session, 10000.0)

    assert float(result.used) == 11000.0
    assert float(result.remaining) == 0.0
    assert result.is_exceeded is True


def test_get_current_excludes_soft_deleted(db_session: Session):
    _create_txn(db_session, 0, 1000.0)

    txn_svc = TransactionService()
    txn = txn_svc.create(
        db_session,
        TransactionCreate(
            date=_quarter_start() + timedelta(days=1),
            description="To delete",
            amount=5000.0,
        ),
    )
    txn_svc.delete(db_session, txn.id)

    svc = LimitService()
    result = svc.get_current(db_session, 10813.50)

    assert float(result.used) == 1000.0
