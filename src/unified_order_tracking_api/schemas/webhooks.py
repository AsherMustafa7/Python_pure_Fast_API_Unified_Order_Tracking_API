from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from unified_order_tracking_api.schemas.shipments import ShipmentStatus


class CourierWebhookEvent(BaseModel):
    event_id: UUID
    tracking_number: str = Field(min_length=5, max_length=50)
    status: ShipmentStatus
    description: str = Field(min_length=3, max_length=500)
    event_timestamp: datetime
    recipient_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )