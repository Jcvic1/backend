from fastapi import FastAPI

from .auth import admin_routes, permission_routes, role_routes, user_routes
from .store import (
    category_route,
    inventory_route,
    order_route,
    product_route,
    store_route,
)


def add_routers(app: FastAPI) -> None:
    "Register routes to app"
    # auth
    app.include_router(user_routes.router, prefix="/api/auth", tags=["auth"])
    app.include_router(
        admin_routes.router, prefix="/api/auth/admin", tags=["auth_admin"]
    )
    app.include_router(
        permission_routes.router, prefix="/api/auth/admin", tags=["auth_admin"]
    )
    app.include_router(
        role_routes.router, prefix="/api/auth/admin", tags=["auth_admin"]
    )

    # store
    app.include_router(category_route.router, prefix="/api/stores", tags=["categories"])
    app.include_router(
        inventory_route.router, prefix="/api/stores", tags=["inventories"]
    )
    app.include_router(order_route.router, prefix="/api/stores", tags=["orders"])
    app.include_router(product_route.router, prefix="/api/stores", tags=["products"])
    app.include_router(store_route.router, prefix="/api/stores", tags=["stores"])
