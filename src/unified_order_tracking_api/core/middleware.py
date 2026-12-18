import logging
import time
from uuid import uuid4

from fastapi import Request


logger = logging.getLogger("unified_order_tracking_api")


async def request_logging_middleware(
    request: Request,
    call_next
):

    request_id = str(uuid4())
    start_time = time.perf_counter()

    logger.info(
        "Request started | ID: %s | Method: %s | Path: %s",
        request_id,
        request.method,
        request.url.path
    )

    try:

        response = await call_next(request)

        process_time = time.perf_counter() - start_time

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(
            round(process_time, 4)
        )

        logger.info(
            "Request completed | ID: %s | Method: %s | "
            "Path: %s | Status: %s | Duration: %.4fs",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            process_time
        )

        return response

    except Exception:

        process_time = time.perf_counter() - start_time

        logger.exception(
            "Request failed | ID: %s | Method: %s | "
            "Path: %s | Duration: %.4fs",
            request_id,
            request.method,
            request.url.path,
            process_time
        )

        raise