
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
    created_at: datetime
    updated_at: datetime
