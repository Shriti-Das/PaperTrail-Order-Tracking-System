
from datetime import date

from backend.dashboard_service import (
    APP_DATE,
    calculate_due_date,
    is_late,
    is_at_risk
)


def get_priority_details(order):
    """
    Calculate the priority score and explanation
    for an individual order.
    """

    if order.stage == "DELIVERED":
        return None

    due_date = calculate_due_date(order)

    score = 0
    reasons = []

    # Rule 1: Late orders get the highest priority
    if is_late(order):
        score += 100
        reasons.append("Order is overdue")

    # Rule 2: Orders approaching their deadline
    elif is_at_risk(order):
        score += 70
        reasons.append("Deadline is approaching")

    # Rule 3: Orders on hold need attention
    if order.stage == "ON_HOLD":
        score += 40
        reasons.append("Order is currently on hold")

    # Rule 4: Missing hold reason needs investigation
    if order.stage == "ON_HOLD" and not order.hold_reason:
        score += 20
        reasons.append("Hold reason is missing")

    # Rule 5: Orders stuck in a stage
    days_in_stage = (APP_DATE - order.stage_since).days

    if days_in_stage >= 3:
        score += 15
        reasons.append(
            f"Order has been in this stage for {days_in_stage} days"
        )

    # Assign priority category
    if score >= 100:
        priority_level = "CRITICAL"
    elif score >= 40:
        priority_level = "HIGH"
    else:   
        priority_level = "NORMAL"

    return {
        "reference": order.reference,
        "customer_name": order.customer_name,
        "service": order.service,
        "stage": order.stage,
        "due_date": due_date,
        "days_in_stage": days_in_stage,
        "priority_score": score,
        "priority_level": priority_level,
        "reasons": reasons
    }


def get_top_priority_orders(db, limit=10):
    """
    Return the top 10 active orders
    that operations should work on first.
    """

    from backend.models import Order

    orders = db.query(Order).all()

    priority_orders = []

    for order in orders:
        details = get_priority_details(order)

        if details is not None:
            priority_orders.append(details)

    # Sort by highest score first,
    # then earliest due date,
    # then longest time in current stage.
    priority_orders.sort(
        key=lambda item: (
            -item["priority_score"],
            item["due_date"] or date.max,
            -item["days_in_stage"]
        )
    )

    return priority_orders[:limit]
