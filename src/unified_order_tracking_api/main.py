
from fastapi import FastAPI
from unified_order_tracking_api.api.routes.health import router as health_router
from unified_order_tracking_api.api.routes.orders import router as orders_router
# feature 3 import
from unified_order_tracking_api.api.routes import shipments
#feature 5 import 
from unified_order_tracking_api.api.routes import webhooks

app = FastAPI(
    title="Unified Order Tracking API",
    description="An API for managing orders and tracking shipments across multiple courier services.",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to Unified Order Tracking API",
        "version": "1.0.0",
        "documentation": "/docs"
    }


app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"]
)

app.include_router(
    orders_router,
    prefix="/api/v1",
    tags=["Orders"]
)

app.include_router(shipments.router, prefix="/api/v1", tags=["Shipments"])

app.include_router(
    webhooks.router,
    prefix="/api/v1",
    tags=["Webhooks"]
)