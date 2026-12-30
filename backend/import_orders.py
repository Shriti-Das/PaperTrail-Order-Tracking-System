
import json
from pathlib import Path
from datetime import date

from backend.database import SessionLocal
from backend.models import Order, OrderHistory


# Locate the sample JSON file
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "sample_orders.json"


def import_orders():

    # Read JSON data
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        orders_data = json.load(file)

    db = SessionLocal()

    try:
        imported_count = 0
        skipped_count = 0

        for item in orders_data:

            # Avoid importing duplicate references
            existing_order = (
                db.query(Order)
                .filter(Order.reference == item["reference"])
                .first()
            )

            if existing_order:
                skipped_count += 1
                continue

            # Normalize email for consistent verification
            normalized_email = item["email"].strip().lower()

            # Convert date strings into Python date objects
            received_date = date.fromisoformat(item["receivedOn"])
            stage_date = date.fromisoformat(item["stageSince"])

            needed_date = (
                date.fromisoformat(item["neededBy"])
                if item["neededBy"]
                else None
            )

            # Create order record
            order = Order(
                reference=item["reference"],
                customer_name=item["customerName"],
                email=normalized_email,
                service=item["service"],
                received_on=received_date,
                stage_since=stage_date,
                needed_by=needed_date,
                stage=item["stage"],
                held_from=item["heldFrom"],
                hold_reason=item["holdReason"]
            )

            db.add(order)
            db.flush()

            # Record initial import in order history
            history = OrderHistory(
                order_id=order.id,
                action="ORDER_IMPORTED",
                old_value=None,
                new_value=order.stage,
                staff_name="System"
            )

            db.add(history)

            imported_count += 1

        db.commit()

        print("Import completed successfully!")
        print("Orders imported:", imported_count)
        print("Orders skipped:", skipped_count)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_orders()
