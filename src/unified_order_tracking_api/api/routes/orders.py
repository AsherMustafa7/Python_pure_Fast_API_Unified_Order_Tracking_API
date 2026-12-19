
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from unified_order_tracking_api.core.dependencies import (
    get_courier_client,
    get_order_service,
    get_shipment_service,
)
from unified_order_tracking_api.integrations.courier_client import CourierClient
from unified_order_tracking_api.schemas.orders import (
    OrderCreate,
    OrderResponse,
)
from unified_order_tracking_api.schemas.tracking import (
    OrderTrackingResponse,
)
from unified_order_tracking_api.services.order_service import OrderService
from unified_order_tracking_api.services.shipment_service import ShipmentService

router = APIRouter()


@router.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_order(
    order_data: OrderCreate,
    service: OrderService = Depends(get_order_service)
) -> OrderResponse:

    return service.create_order(order_data)


@router.get(
    "/orders",
    response_model=list[OrderResponse]
)
async def get_all_orders(
    service: OrderService = Depends(get_order_service)
) -> list[OrderResponse]:

    return service.get_all_orders()


@router.get(
    "/orders/{order_id}",
    response_model=OrderResponse
)
async def get_order(
    order_id: UUID,
    service: OrderService = Depends(get_order_service)
) -> OrderResponse:

    order = service.get_order(order_id)

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    return order


@router.get(
    "/orders/{order_id}/tracking",
    response_model=OrderTrackingResponse
)
async def track_order(
    order_id: UUID,
    response: Response,
    order_service: OrderService = Depends(get_order_service),
    shipment_service: ShipmentService = Depends(get_shipment_service),
    courier_client: CourierClient = Depends(get_courier_client),
) -> OrderTrackingResponse:

    order = order_service.get_order(order_id)

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    shipment = shipment_service.get_shipment_by_order_id(order_id)

    if shipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shipment not found for this order"
        )

    results, errors = await courier_client.fetch_all_tracking(
        shipment.tracking_number
    )

    partial = len(errors) > 0

    response.headers["X-Partial-Result"] = str(partial).lower()

    return OrderTrackingResponse(
        order_id=order_id,
        results=results,
        errors=errors,
        partial=partial,
    )
