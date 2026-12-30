
from datetime import date, timedelta

from backend.models import Order


# Fixed date for the assignment
APP_DATE = date(2027, 1, 11)


# Service turnaround targets in working days
SERVICE_SLA = {
    "POLICE_CERT": 10,
    "APOSTILLE": 7,
    "FINGERPRINT": 3
}


def add_working_days(start_date, number_of_days):
    """Add working days, excluding Saturdays and Sundays."""

    current_date = start_date
    days_added = 0

    while days_added < number_of_days:
        current_date += timedelta(days=1)

        if current_date.weekday() < 5:
            days_added += 1

    return current_date


def calculate_due_date(order):
    """
    Use the supplied needed-by date when available.
    Otherwise calculate the deadline using the service SLA.
    """

    if order.needed_by:
        return order.needed_by

    sla_days = SERVICE_SLA.get(order.service)

    if sla_days is None:
        return None

    return add_working_days(order.received_on, sla_days)


def is_late(order):
    """Check whether an order has passed its due date."""

    due_date = calculate_due_date(order)

    return (
        due_date is not None
        and due_date < APP_DATE
        and order.stage != "DELIVERED"
    )


def is_at_risk(order):
    """Check whether an order is due today or within two working days."""

    due_date = calculate_due_date(order)

    if due_date is None or order.stage == "DELIVERED":
        return False

    risk_deadline = add_working_days(APP_DATE, 2)

    return APP_DATE <= due_date <= risk_deadline


def get_dashboard_data(db):
    """Generate summary information for the operations dashboard."""

    orders = db.query(Order).order_by(Order.reference).all()

    stages = [
        "RECEIVED",
        "DOCS_CHECKED",
        "SUBMITTED",
        "ISSUED",
        "DELIVERED",
        "ON_HOLD"
    ]

    stage_counts = {
        stage: sum(1 for order in orders if order.stage == stage)
        for stage in stages
    }

    late_orders = [
        order for order in orders if is_late(order)
    ]

    at_risk_orders = [
        order for order in orders if is_at_risk(order)
    ]

    return {
        "application_date": APP_DATE,
        "total_orders": len(orders),
        "stage_counts": stage_counts,
        "late_count": len(late_orders),
        "at_risk_count": len(at_risk_orders),
        "late_orders": late_orders,
        "at_risk_orders": at_risk_orders
    }
