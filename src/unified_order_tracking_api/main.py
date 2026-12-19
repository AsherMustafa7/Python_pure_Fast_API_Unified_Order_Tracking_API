
import logging
from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from unified_order_tracking_api.api.routes import shipments, webhooks
from unified_order_tracking_api.api.routes.health import router as health_router
from unified_order_tracking_api.api.routes.orders import router as orders_router
from unified_order_tracking_api.core.config import settings
from unified_order_tracking_api.core.dependencies import verify_api_key
from unified_order_tracking_api.core.exceptions import AppException
from unified_order_tracking_api.core.logging_config import configure_logging
from unified_order_tracking_api.core.middleware import request_logging_middleware
from unified_order_tracking_api.integrations.courier_client import CourierClient

configure_logging()
logger = logging.getLogger("unified_order_tracking_api")


@asynccontextmanager
async def lifespan(app: FastAPI):

    async with httpx.AsyncClient() as http_client:

        app.state.http_client = http_client

        app.state.courier_client = CourierClient(
            http_client=http_client,
            timeout=settings.COURIER_TIMEOUT_SECONDS,
            max_concurrent_requests=3,
        )

        yield


app = FastAPI(
    title="Unified Order Tracking API",
    description="An API for managing orders and tracking shipments across multiple courier services.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to Unified Order Tracking API",
        "version": "1.0.0",
        "documentation": "/docs",
    }


# Public health endpoint
app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"],
)


# Protected API endpoints
app.include_router(
    orders_router,
    prefix="/api/v1",
    tags=["Orders"],
    dependencies=[Depends(verify_api_key)],
)

app.include_router(
    shipments.router,
    prefix="/api/v1",
    tags=["Shipments"],
    dependencies=[Depends(verify_api_key)],
)

app.include_router(
    webhooks.router,
    prefix="/api/v1",
    tags=["Webhooks"],
    dependencies=[Depends(verify_api_key)],
)


# Request logging middleware
app.middleware("http")(request_logging_middleware)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "details": None,
            }
        },
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        headers=exc.headers,
        content={
            "error": {
                "code": "HTTP_ERROR",
                "message": (
                    exc.detail
                    if isinstance(exc.detail, str)
                    else "An HTTP error occurred."
                ),
                "details": None,
            }
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed.",
                "details": jsonable_encoder(exc.errors()),
            }
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "Unhandled application exception | Path: %s",
        request.url.path,
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred.",
                "details": None,
            }
        },
    )
