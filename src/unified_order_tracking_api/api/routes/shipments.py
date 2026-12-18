from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from unified_order_tracking_api.schemas.shipments import (
    DeliveryAttemptCreate,
    ShipmentCreate,
    ShipmentResponse,
    ShipmentStatusUpdate,
)

from unified_order_tracking_api.services.shipment_service import (
    shipment_service,
)


router = APIRouter()


@router.post(
    "/shipments",
    response_model=ShipmentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_shipment(
    shipment_data: ShipmentCreate
) -> ShipmentResponse:

    try:
        return shipment_service.create_shipment(shipment_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.get(
    "/shipments",
    response_model=list[ShipmentResponse]
)
async def get_all_shipments() -> list[ShipmentResponse]:

    return shipment_service.get_all_shipments()


@router.get(
    "/shipments/track/{tracking_number}",
    response_model=ShipmentResponse
)
async def track_shipment(
    tracking_number: str
) -> ShipmentResponse:

    shipment = shipment_service.track_shipment(tracking_number)

    if shipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shipment not found"
        )

    return shipment


@router.get(
    "/shipments/{shipment_id}",
    response_model=ShipmentResponse
)
async def get_shipment(
    shipment_id: UUID
) -> ShipmentResponse:

    shipment = shipment_service.get_shipment(shipment_id)

    if shipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shipment not found"
        )

    return shipment


@router.patch(
    "/shipments/{shipment_id}/status",
    response_model=ShipmentResponse
)
async def update_shipment_status(
    shipment_id: UUID,
    status_data: ShipmentStatusUpdate
) -> ShipmentResponse:

    try:
        shipment = shipment_service.update_shipment_status(
            shipment_id,
            status_data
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


@router.post(
    "/shipments/{shipment_id}/delivery-attempts",
    response_model=ShipmentResponse,
    status_code=status.HTTP_200_OK
)
async def record_delivery_attempt(
    shipment_id: UUID,
    attempt_data: DeliveryAttemptCreate
) -> ShipmentResponse:

    try:
        shipment = shipment_service.record_delivery_attempt(
            shipment_id,
            attempt_data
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