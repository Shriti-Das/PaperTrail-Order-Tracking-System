
from backend.database import SessionLocal
from backend.models import Order

db = SessionLocal()

try:
    orders = db.query(Order).order_by(Order.reference).all()

    print("\n========== PAPERTRAIL ORDERS ==========\n")

    for order in orders:
        print("Reference:", order.reference)
        print("Customer:", order.customer_name)
        print("Email:", order.email)
        print("Service:", order.service)
        print("Received On:", order.received_on)
        print("Current Stage:", order.stage)
        print("Needed By:", order.needed_by)
        print("Held From:", order.held_from)
        print("Hold Reason:", order.hold_reason)
        print("--------------------------------------")

    print("\nTotal Orders:", len(orders))

finally:
    db.close()
