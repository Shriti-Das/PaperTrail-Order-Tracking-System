
from datetime import date

from backend.models import Order, OrderHistory


# Fixed application date provided in the assignment
APP_DATE = date(2027, 1, 11)


# Normal order progression
ORDER_STAGES = [
    "RECEIVED",
    "DOCS_CHECKED",
    "SUBMITTED",
    "ISSUED",
    "DELIVERED"
]


def record_history(
    db,
    order,
    action,
    old_value,
    new_value,
    staff_name
):
    """Record an action performed on an order."""

    history = OrderHistory(
        order_id=order.id,
        action=action,
        old_value=old_value,
        new_value=new_value,
        staff_name=staff_name
    )

    db.add(history)


def move_to_next_stage(db, order, staff_name):
    """Move an order to its next valid stage."""

    if order.stage == "ON_HOLD":
        raise ValueError("Resume the order before changing its stage.")

    if order.stage not in ORDER_STAGES:
        raise ValueError("Invalid order stage.")

    current_index = ORDER_STAGES.index(order.stage)

    if current_index == len(ORDER_STAGES) - 1:
        raise ValueError("Order is already delivered.")

    old_stage = order.stage
    new_stage = ORDER_STAGES[current_index + 1]

    order.stage = new_stage
    order.stage_since = APP_DATE

    record_history(
        db,
        order,
        "STAGE_UPDATED",
        old_stage,
        new_stage,
        staff_name
    )

    db.commit()
    db.refresh(order)

    return order


def put_on_hold(db, order, reason, staff_name):
    """Put an order on hold with a mandatory reason."""

    if order.stage == "ON_HOLD":
        raise ValueError("Order is already on hold.")

    if order.stage == "DELIVERED":
        raise ValueError("A delivered order cannot be put on hold.")

    if not reason or not reason.strip():
        raise ValueError("A hold reason is required.")

    old_stage = order.stage

    order.held_from = old_stage
    order.stage = "ON_HOLD"
    order.stage_since = APP_DATE
    order.hold_reason = reason.strip()

    record_history(
        db,
        order,
        "ORDER_ON_HOLD",
        old_stage,
        "ON_HOLD",
        staff_name
    )

    db.commit()
    db.refresh(order)

    return order


def resume_order(db, order, staff_name):
    """Resume an order from its previous stage."""

    if order.stage != "ON_HOLD":
        raise ValueError("Only orders on hold can be resumed.")

    if not order.held_from:
        raise ValueError("Previous stage information is missing.")

    old_stage = "ON_HOLD"
    new_stage = order.held_from

    if new_stage not in ORDER_STAGES:
        raise ValueError("Cannot resume: previous stage is invalid.")

    order.stage = new_stage
    order.stage_since = APP_DATE
    order.held_from = None
    order.hold_reason = None

    record_history(
        db,
        order,
        "ORDER_RESUMED",
        old_stage,
        new_stage,
        staff_name
    )

    db.commit()
    db.refresh(order)

    return order
