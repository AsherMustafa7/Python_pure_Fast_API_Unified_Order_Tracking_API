
from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from unified_order_tracking_api.schemas.orders import (
    OrderCreate,
    OrderResponse,
)

from unified_order_tracking_api.services.order_service import order_service


router = APIRouter()


@router.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_order(order_data: OrderCreate) -> OrderResponse:

    return order_service.create_order(order_data)


@router.get(
    "/orders",
    response_model=list[OrderResponse]
)
async def get_all_orders() -> list[OrderResponse]:

    return order_service.get_all_orders()


@router.get(
    "/orders/{order_id}",
    response_model=OrderResponse
)
async def get_order(order_id: UUID) -> OrderResponse:

    order = order_service.get_order(order_id)

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    return order
