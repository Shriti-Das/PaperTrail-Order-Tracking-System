
import pytest
from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base
from backend.models import Order
from backend.order_service import (
    move_to_next_stage,
    put_on_hold,
    resume_order
)


# Create a separate temporary database for testing
@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    session = TestingSession()

    yield session

    session.close()
    engine.dispose()


# Create a sample order for our tests
@pytest.fixture
def sample_order(db):
    order = Order(
        reference="TEST-001",
        customer_name="Test Customer",
        email="test@example.com",
        service="POLICE_CERT",
        received_on=date(2027, 1, 1),
        stage_since=date(2027, 1, 1),
        needed_by=date(2027, 1, 20),
        stage="RECEIVED"
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    return order


def test_move_to_next_stage(db, sample_order):
    move_to_next_stage(db, sample_order, "Admin")

    assert sample_order.stage == "DOCS_CHECKED"


def test_delivered_order_cannot_move(db, sample_order):
    sample_order.stage = "DELIVERED"
    db.commit()

    with pytest.raises(ValueError):
        move_to_next_stage(db, sample_order, "Admin")


def test_hold_requires_reason(db, sample_order):
    with pytest.raises(ValueError):
        put_on_hold(db, sample_order, "   ", "Admin")


def test_order_can_be_put_on_hold(db, sample_order):
    put_on_hold(
        db,
        sample_order,
        "Missing passport scan",
        "Admin"
    )

    assert sample_order.stage == "ON_HOLD"
    assert sample_order.held_from == "RECEIVED"
    assert sample_order.hold_reason == "Missing passport scan"


def test_order_can_be_resumed(db, sample_order):
    put_on_hold(
        db,
        sample_order,
        "Missing passport scan",
        "Admin"
    )

    resume_order(db, sample_order, "Admin")

    assert sample_order.stage == "RECEIVED"
    assert sample_order.held_from is None
    assert sample_order.hold_reason is None


def test_normal_order_cannot_be_resumed(db, sample_order):
    with pytest.raises(ValueError):
        resume_order(db, sample_order, "Admin")


def test_delivered_order_cannot_be_put_on_hold(db, sample_order):
    sample_order.stage = "DELIVERED"
    db.commit()

    with pytest.raises(ValueError):
        put_on_hold(
            db,
            sample_order,
            "Testing reason",
            "Admin"
        )


def test_order_on_hold_cannot_move_to_next_stage(db, sample_order):
    put_on_hold(
        db,
        sample_order,
        "Missing documents",
        "Admin"
    )

    with pytest.raises(ValueError):
        move_to_next_stage(db, sample_order, "Admin")


def test_hold_reason_is_trimmed(db, sample_order):
    put_on_hold(
        db,
        sample_order,
        "  Missing passport scan  ",
        "Admin"
    )

    assert sample_order.hold_reason == "Missing passport scan"


def test_stage_update_creates_history(db, sample_order):
    move_to_next_stage(db, sample_order, "Admin")

    history = sample_order.history

    assert len(history) == 1
    assert history[0].action == "STAGE_UPDATED"
    assert history[0].old_value == "RECEIVED"
    assert history[0].new_value == "DOCS_CHECKED"
    assert history[0].staff_name == "Admin"
