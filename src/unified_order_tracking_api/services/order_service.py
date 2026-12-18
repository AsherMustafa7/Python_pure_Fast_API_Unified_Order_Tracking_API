
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from unified_order_tracking_api.schemas.orders import (
    OrderCreate,
    OrderItemResponse,
    OrderResponse,
    OrderStatus,
)


class OrderService:

    def __init__(self) -> None:
        self.orders: dict[UUID, OrderResponse] = {}

    def create_order(self, order_data: OrderCreate) -> OrderResponse:

        order_id = uuid4()

        items = [
            OrderItemResponse(
                product_name=item.product_name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.quantity * item.unit_price
            )
            for item in order_data.items
        ]

        total_amount = sum(
            (item.subtotal for item in items),
            Decimal("0.00")
        )

        order = OrderResponse(
            order_id=order_id,
            customer_name=order_data.customer_name,
            customer_email=order_data.customer_email,
            items=items,
            total_amount=total_amount,
            status=OrderStatus.PENDING,
            created_at=datetime.now(timezone.utc)
        )

        self.orders[order_id] = order

        return order

    def get_order(self, order_id: UUID) -> OrderResponse | None:
        return self.orders.get(order_id)

    def get_all_orders(self) -> list[OrderResponse]:
        return list(self.orders.values())


order_service = OrderService()
