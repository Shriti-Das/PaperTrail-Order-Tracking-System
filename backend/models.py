
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from backend.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    # Customer and order details
    reference = Column(String, unique=True, index=True, nullable=False)
    customer_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    service = Column(String, nullable=False)

    # Important dates
    received_on = Column(Date, nullable=False)
    stage_since = Column(Date, nullable=False)
    needed_by = Column(Date, nullable=True)

    # Order status
    stage = Column(String, nullable=False)

    # Hold information
    held_from = Column(String, nullable=True)
    hold_reason = Column(String, nullable=True)

    # Database creation timestamp
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationship with order history
    history = relationship(
        "OrderHistory",
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderHistory.timestamp"
    )


class OrderHistory(Base):
    __tablename__ = "order_history"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False
    )

    action = Column(String, nullable=False)
    old_value = Column(String, nullable=True)
    new_value = Column(String, nullable=True)
    staff_name = Column(String, nullable=False)

    timestamp = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    order = relationship("Order", back_populates="history")
