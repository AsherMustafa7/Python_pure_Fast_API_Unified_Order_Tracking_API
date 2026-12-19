
import httpx
from fastapi import Header, HTTPException, Request, status

from unified_order_tracking_api.core.config import settings
from unified_order_tracking_api.integrations.courier_client import CourierClient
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


def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


def get_courier_client(request: Request) -> CourierClient:
    return request.app.state.courier_client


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
