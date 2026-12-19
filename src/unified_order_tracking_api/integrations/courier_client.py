
import asyncio

import httpx

from unified_order_tracking_api.schemas.tracking import (
    CourierTrackingError,
    CourierTrackingResult,
)

COURIER_BASE_URL = "http://127.0.0.1:9001"

COURIERS = (
    "swiftkart",
    "bluepost",
    "dashline",
)


class CourierClient:

    def __init__(
        self,
        http_client: httpx.AsyncClient,
        timeout: float = 2.0,
        max_concurrent_requests: int = 3,
    ) -> None:
        self.http_client = http_client
        self.timeout = timeout
        self.semaphore = asyncio.Semaphore(max_concurrent_requests)

    async def fetch_tracking(
        self,
        courier: str,
        tracking_number: str,
    ) -> CourierTrackingResult:

        async with self.semaphore:
            response = await self.http_client.get(
                f"{COURIER_BASE_URL}/{courier}/tracking/{tracking_number}",
                timeout=self.timeout,
            )

            response.raise_for_status()

            return CourierTrackingResult(
                courier=courier,
                **response.json(),
            )

    async def fetch_all_tracking(
        self,
        tracking_number: str,
    ) -> tuple[list[CourierTrackingResult], list[CourierTrackingError]]:

        responses = await asyncio.gather(
            *(
                self.fetch_tracking(courier, tracking_number)
                for courier in COURIERS
            ),
            return_exceptions=True,
        )

        results: list[CourierTrackingResult] = []
        errors: list[CourierTrackingError] = []

        for courier, response in zip(COURIERS, responses):

            if isinstance(response, Exception):

                if isinstance(response, httpx.TimeoutException):
                    reason = f"Timeout after {self.timeout} seconds"
                else:
                    reason = str(response) or type(response).__name__

                errors.append(
                    CourierTrackingError(
                        courier=courier,
                        reason=reason,
                    )
                )

            else:
                results.append(response)

        return results, errors
