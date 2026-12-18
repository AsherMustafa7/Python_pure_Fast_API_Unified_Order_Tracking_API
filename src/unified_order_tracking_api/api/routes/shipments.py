
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from unified_order_tracking_api.core.dependencies import get_shipment_service
from unified_order_tracking_api.services.shipment_service import ShipmentService

from unified_order_tracking_api.schemas.shipments import (
    DeliveryAttemptCreate,
    ShipmentCreate,
    ShipmentResponse,
    ShipmentStatusUpdate,
)


router = APIRouter()


@router.post(
    "/shipments",
    response_model=ShipmentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_shipment(
    shipment_data: ShipmentCreate,
    service: ShipmentService = Depends(get_shipment_service)
) -> ShipmentResponse:

    try:
        return service.create_shipment(shipment_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.get(
    "/shipments",
    response_model=list[ShipmentResponse]
)
async def get_all_shipments(
    service: ShipmentService = Depends(get_shipment_service)
) -> list[ShipmentResponse]:

    return service.get_all_shipments()


@router.get(
    "/shipments/track/{tracking_number}",
    response_model=ShipmentResponse
)
async def track_shipment(
    tracking_number: str,
    service: ShipmentService = Depends(get_shipment_service)
) -> ShipmentResponse:

    shipment = service.track_shipment(tracking_number)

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
    shipment_id: UUID,
    service: ShipmentService = Depends(get_shipment_service)
) -> ShipmentResponse:

    shipment = service.get_shipment(shipment_id)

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
    status_data: ShipmentStatusUpdate,
    service: ShipmentService = Depends(get_shipment_service)
) -> ShipmentResponse:

    try:
        shipment = service.update_shipment_status(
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
    attempt_data: DeliveryAttemptCreate,
    service: ShipmentService = Depends(get_shipment_service)
) -> ShipmentResponse:

    try:
        shipment = service.record_delivery_attempt(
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
