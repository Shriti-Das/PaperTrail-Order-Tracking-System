
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.dashboard_service import (
    get_dashboard_data,
    is_late,
    is_at_risk
)
from backend.database import SessionLocal
from backend.models import Order
from backend.schemas import (
    OrderResponse,
    HoldRequest,
    StaffRequest,
    CustomerTrackingRequest
)
from backend.order_service import (
    move_to_next_stage,
    put_on_hold,
    resume_order
)
from backend.priority_service import get_top_priority_orders

app = FastAPI(
    title="PaperTrail Order Tracking System",
    description="Backend for managing customer orders",
    version="1.0"
)


# Database session dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# Home route
@app.get("/")
def home():
    return {
        "message": "Welcome to PaperTrail Order Tracking System"
    }


# Get all orders
@app.get("/orders", response_model=list[OrderResponse])
def get_orders(db: Session = Depends(get_db)):
    return db.query(Order).order_by(Order.reference).all()



# Filter orders by stage, late status or at-risk status
@app.get("/orders/filter")
def filter_orders(
    stage: str = None,
    late: bool = None,
    at_risk: bool = None,
    db: Session = Depends(get_db)
):
    orders = db.query(Order).order_by(Order.reference).all()

    valid_stages = [
        "RECEIVED",
        "DOCS_CHECKED",
        "SUBMITTED",
        "ISSUED",
        "DELIVERED",
        "ON_HOLD"
    ]

    if stage:
        stage = stage.strip().upper()

        if stage not in valid_stages:
            raise HTTPException(
                status_code=400,
                detail="Invalid order stage"
            )

        orders = [
            order for order in orders
            if order.stage == stage
        ]

    if late is not None:
        orders = [
            order for order in orders
            if is_late(order) == late
        ]

    if at_risk is not None:
        orders = [
            order for order in orders
            if is_at_risk(order) == at_risk
        ]

    return orders



# Get one order by reference
@app.get("/orders/{reference}", response_model=OrderResponse)
def get_order(reference: str, db: Session = Depends(get_db)):
    order = db.query(Order).filter(
        Order.reference == reference
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order


# Move an order to its next stage
@app.post("/orders/{reference}/next", response_model=OrderResponse)
def update_stage(
    reference: str,
    request: StaffRequest,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.reference == reference
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    try:
        return move_to_next_stage(db, order, request.staff_name)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# Put an order on hold
@app.post("/orders/{reference}/hold", response_model=OrderResponse)
def hold_order(
    reference: str,
    request: HoldRequest,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.reference == reference
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    try:
        return put_on_hold(
            db,
            order,
            request.reason,
            request.staff_name
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# Resume an order
@app.post("/orders/{reference}/resume", response_model=OrderResponse)
def resume(
    reference: str,
    request: StaffRequest,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.reference == reference
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    try:
        return resume_order(db, order, request.staff_name)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# Customer order tracking
@app.post("/track", response_model=OrderResponse)
def track_order(
    request: CustomerTrackingRequest,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.reference == request.reference
    ).first()

    if not order or order.email.strip().lower() != request.email.strip().lower():
        raise HTTPException(
            status_code=404,
            detail="Invalid order reference or email"
        )

    return order


# Get order history
@app.get("/orders/{reference}/history")
def get_order_history(
    reference: str,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.reference == reference
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return [
        {
            "action": entry.action,
            "old_value": entry.old_value,
            "new_value": entry.new_value,
            "staff_name": entry.staff_name,
            "timestamp": entry.timestamp
        }
        for entry in order.history
    ]
@app.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return get_dashboard_data(db)


# Get the top 10 priority orders
@app.get("/priority-orders")
def priority_orders(db: Session = Depends(get_db)):
    return get_top_priority_orders(db, limit=10)

