from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ShipmentStatus(str, Enum):
    CREATED = "CREATED"
    PICKED_UP = "PICKED_UP"
    IN_TRANSIT = "IN_TRANSIT"
    OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"
    DELIVERED = "DELIVERED"
    FAILED = "FAILED"


class ShipmentCreate(BaseModel):
    order_id: UUID
    origin: str = Field(min_length=2, max_length=150)
    destination: str = Field(min_length=2, max_length=150)


class ShipmentStatusUpdate(BaseModel):
    status: ShipmentStatus


class DeliveryAttemptCreate(BaseModel):
    successful: bool
    recipient_name: str | None = Field(default=None, min_length=2, max_length=100)
    notes: str | None = Field(default=None, max_length=500)


class DeliveryAttempt(BaseModel):
    attempt_number: int
    attempted_at: datetime
    successful: bool
    recipient_name: str | None = None
    notes: str | None = None


class TrackingHistoryEntry(BaseModel):
    status: ShipmentStatus
    description: str
    timestamp: datetime


class ShipmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    shipment_id: UUID
    order_id: UUID
    tracking_number: str
    origin: str
    destination: str
    status: ShipmentStatus
    tracking_history: list[TrackingHistoryEntry]
    delivery_attempts: list[DeliveryAttempt]
    delivered_at: datetime | None = None
    created_at: datetime
    updated_at: datetime