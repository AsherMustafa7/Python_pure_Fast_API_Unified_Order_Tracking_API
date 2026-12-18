
from fastapi import Header, HTTPException, status

from unified_order_tracking_api.core.config import settings

from unified_order_tracking_api.services.order_service import (
    OrderService,
    order_service,
)

from unified_order_tracking_api.services.shipment_service import (
    ShipmentService,
    shipment_service,
)


def get_order_service() -> OrderService:
    return order_service


def get_shipment_service() -> ShipmentService:
    return shipment_service


def verify_api_key(
    x_api_key: str | None = Header(default=None)
) -> None:

    allowed_api_keys = [
        key.strip()
        for key in settings.API_KEYS.split(",")
        if key.strip()
    ]

    if not x_api_key or x_api_key not in allowed_api_keys:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )