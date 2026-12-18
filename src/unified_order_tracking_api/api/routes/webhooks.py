from fastapi import APIRouter, HTTPException, status

from unified_order_tracking_api.schemas.shipments import ShipmentResponse
from unified_order_tracking_api.schemas.webhooks import CourierWebhookEvent

from unified_order_tracking_api.services.shipment_service import (
    shipment_service,
)


router = APIRouter()


@router.post(
    "/webhooks/courier-events",
    response_model=ShipmentResponse,
    status_code=status.HTTP_200_OK
)
async def receive_courier_webhook(
    event: CourierWebhookEvent
) -> ShipmentResponse:

    try:
        shipment = shipment_service.process_webhook_event(event)

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )

    if shipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shipment not found"
        )

    return shipment