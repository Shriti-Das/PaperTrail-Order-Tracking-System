
from pydantic import BaseModel, EmailStr, Field
from datetime import date
from typing import Optional


class OrderResponse(BaseModel):
    reference: str
    customer_name: str
    email: EmailStr
    service: str
    received_on: date
    stage_since: date
    needed_by: Optional[date] = None
    stage: str
    held_from: Optional[str] = None
    hold_reason: Optional[str] = None

    class Config:
        from_attributes = True


class HoldRequest(BaseModel):
    reason: str = Field(
        min_length=1,
        max_length=500,
        description="Reason for putting an order on hold"
    )
    staff_name: str = Field(min_length=1, max_length=100)


class StaffRequest(BaseModel):
    staff_name: str = Field(min_length=1, max_length=100)


class CustomerTrackingRequest(BaseModel):
    reference: str
    email: EmailStr
