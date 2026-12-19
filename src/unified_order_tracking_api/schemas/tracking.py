from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CourierTrackingResult(BaseModel):
    courier: str
    status: str
    last_update: datetime


class CourierTrackingError(BaseModel):
    courier: str
    reason: str


class OrderTrackingResponse(BaseModel):
    order_id: UUID
    results: list[CourierTrackingResult]
    errors: list[CourierTrackingError]
    partial: bool