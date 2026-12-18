from datetime import datetime, timezone
from uuid import UUID, uuid4

from unified_order_tracking_api.schemas.shipments import (
    DeliveryAttempt,
    DeliveryAttemptCreate,
    ShipmentCreate,
    ShipmentResponse,
    ShipmentStatus,
    ShipmentStatusUpdate,
    TrackingHistoryEntry,
)

from unified_order_tracking_api.services.order_service import order_service


class ShipmentService:

    def __init__(self) -> None:
        self.shipments: dict[UUID, ShipmentResponse] = {}

        self.allowed_transitions = {
            ShipmentStatus.CREATED: {
                ShipmentStatus.PICKED_UP,
                ShipmentStatus.FAILED,
            },
            ShipmentStatus.PICKED_UP: {
                ShipmentStatus.IN_TRANSIT,
                ShipmentStatus.FAILED,
            },
            ShipmentStatus.IN_TRANSIT: {
                ShipmentStatus.OUT_FOR_DELIVERY,
                ShipmentStatus.FAILED,
            },
            ShipmentStatus.OUT_FOR_DELIVERY: {
                ShipmentStatus.IN_TRANSIT,
                ShipmentStatus.FAILED,
            },
            ShipmentStatus.DELIVERED: set(),
            ShipmentStatus.FAILED: set(),
        }

    def create_shipment(
        self,
        shipment_data: ShipmentCreate
    ) -> ShipmentResponse:

        # Verify that the associated order exists
        order = order_service.get_order(shipment_data.order_id)

        if order is None:
            raise ValueError("Order not found. Cannot create shipment.")

        shipment_id = uuid4()
        tracking_number = f"TRK-{uuid4().hex[:12].upper()}"

        current_time = datetime.now(timezone.utc)

        initial_history = TrackingHistoryEntry(
            status=ShipmentStatus.CREATED,
            description="Shipment created successfully.",
            timestamp=current_time
        )

        shipment = ShipmentResponse(
            shipment_id=shipment_id,
            order_id=shipment_data.order_id,
            tracking_number=tracking_number,
            origin=shipment_data.origin,
            destination=shipment_data.destination,
            status=ShipmentStatus.CREATED,
            tracking_history=[initial_history],
            delivery_attempts=[],
            delivered_at=None,
            created_at=current_time,
            updated_at=current_time
        )

        self.shipments[shipment_id] = shipment

        return shipment

    def get_shipment(
        self,
        shipment_id: UUID
    ) -> ShipmentResponse | None:

        return self.shipments.get(shipment_id)

    def get_all_shipments(self) -> list[ShipmentResponse]:

        return list(self.shipments.values())

    def track_shipment(
        self,
        tracking_number: str
    ) -> ShipmentResponse | None:

        for shipment in self.shipments.values():

            if shipment.tracking_number == tracking_number:
                return shipment

        return None

    def update_shipment_status(
        self,
        shipment_id: UUID,
        status_data: ShipmentStatusUpdate
    ) -> ShipmentResponse | None:

        shipment = self.shipments.get(shipment_id)

        if shipment is None:
            return None

        allowed_statuses = self.allowed_transitions[shipment.status]

        if status_data.status not in allowed_statuses:

            raise ValueError(
                f"Invalid status transition: "
                f"{shipment.status.value} -> {status_data.status.value}"
            )

        current_time = datetime.now(timezone.utc)

        history_entry = TrackingHistoryEntry(
            status=status_data.status,
            description=(
                f"Shipment status updated to "
                f"{status_data.status.value}."
            ),
            timestamp=current_time
        )

        updated_shipment = shipment.model_copy(
            update={
                "status": status_data.status,
                "tracking_history": [
                    *shipment.tracking_history,
                    history_entry
                ],
                "updated_at": current_time
            }
        )

        self.shipments[shipment_id] = updated_shipment

        return updated_shipment

    def record_delivery_attempt(
        self,
        shipment_id: UUID,
        attempt_data: DeliveryAttemptCreate
    ) -> ShipmentResponse | None:

        shipment = self.shipments.get(shipment_id)

        if shipment is None:
            return None

        if shipment.status != ShipmentStatus.OUT_FOR_DELIVERY:

            raise ValueError(
                "Delivery attempts can only be recorded "
                "when the shipment is OUT_FOR_DELIVERY."
            )

        if attempt_data.successful and not attempt_data.recipient_name:

            raise ValueError(
                "Recipient name is required for successful delivery."
            )

        current_time = datetime.now(timezone.utc)

        attempt = DeliveryAttempt(
            attempt_number=len(shipment.delivery_attempts) + 1,
            attempted_at=current_time,
            successful=attempt_data.successful,
            recipient_name=attempt_data.recipient_name,
            notes=attempt_data.notes
        )

        updated_attempts = [
            *shipment.delivery_attempts,
            attempt
        ]

        update_data = {
            "delivery_attempts": updated_attempts,
            "updated_at": current_time
        }

        if attempt_data.successful:

            history_entry = TrackingHistoryEntry(
                status=ShipmentStatus.DELIVERED,
                description=(
                    f"Shipment successfully delivered to "
                    f"{attempt_data.recipient_name}."
                ),
                timestamp=current_time
            )

            update_data.update({
                "status": ShipmentStatus.DELIVERED,
                "delivered_at": current_time,
                "tracking_history": [
                    *shipment.tracking_history,
                    history_entry
                ]
            })

        updated_shipment = shipment.model_copy(
            update=update_data
        )

        self.shipments[shipment_id] = updated_shipment

        return updated_shipment


shipment_service = ShipmentService()