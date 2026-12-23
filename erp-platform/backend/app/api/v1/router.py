from fastapi import APIRouter

from app.api.v1.routes import health
from app.modules.audit.presentation.router import router as audit_router
from app.modules.auth.presentation.router import router as auth_router
from app.modules.categories.presentation.router import router as categories_router
from app.modules.companies.presentation.router import router as companies_router
from app.modules.crm.presentation.meta_router import router as crm_meta_router
from app.modules.crm.presentation.router import router as crm_router
from app.modules.customers.presentation.router import router as customers_router
from app.modules.inventory.presentation.receiving_router import router as receiving_router
from app.modules.inventory.presentation.router import router as inventory_router
from app.modules.inventory.presentation.warehouse_location_router import (
    router as warehouse_locations_router,
)
from app.modules.inventory.presentation.warehouse_router import router as warehouses_router
from app.modules.inventory.presentation.warehouse_zone_router import (
    router as warehouse_zones_router,
)
from app.modules.products.presentation.router import router as products_router
from app.modules.restaurant.presentation.router import router as restaurant_router
from app.modules.support.presentation.router import router as support_router
from app.modules.users.presentation.router import router as users_router
from app.shared.demo.router import router as demo_router

api_router = APIRouter()
api_router.include_router(audit_router)
api_router.include_router(auth_router)
api_router.include_router(categories_router)
api_router.include_router(companies_router)
api_router.include_router(customers_router)
api_router.include_router(crm_router)
api_router.include_router(crm_meta_router)
api_router.include_router(inventory_router)
api_router.include_router(receiving_router)
api_router.include_router(warehouses_router)
api_router.include_router(warehouse_zones_router)
api_router.include_router(warehouse_locations_router)
api_router.include_router(products_router)
api_router.include_router(restaurant_router)
api_router.include_router(support_router)
api_router.include_router(users_router)
api_router.include_router(demo_router)
api_router.include_router(health.router, prefix="/health", tags=["Health"])
