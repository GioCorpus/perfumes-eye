from fastapi import APIRouter

from app.api.v1.endpoints import auth, brands, cart, categories, products, whatsapp
from app.api.v1.endpoints.admin import brands as admin_brands
from app.api.v1.endpoints.admin import categories as admin_categories
from app.api.v1.endpoints.admin import dashboard as admin_dashboard
from app.api.v1.endpoints.admin import inventory as admin_inventory
from app.api.v1.endpoints.admin import orders as admin_orders
from app.api.v1.endpoints.admin import products as admin_products
from app.api.v1.endpoints.admin import suppliers as admin_suppliers
from app.api.v1.endpoints.admin import whatsapp as admin_whatsapp

api_router = APIRouter()

# Public endpoints
api_router.include_router(auth.router)
api_router.include_router(products.router)
api_router.include_router(brands.router)
api_router.include_router(categories.router)
api_router.include_router(cart.router, prefix="/cart", tags=["Cart"])
api_router.include_router(whatsapp.router, prefix="/whatsapp", tags=["WhatsApp"])

# Admin endpoints (protected)
api_router.include_router(admin_dashboard.router, prefix="/admin")
api_router.include_router(admin_orders.router, prefix="/admin")
api_router.include_router(admin_brands.router, prefix="/admin")
api_router.include_router(admin_categories.router, prefix="/admin")
api_router.include_router(admin_suppliers.router, prefix="/admin")
api_router.include_router(admin_products.router, prefix="/admin")
api_router.include_router(admin_inventory.router, prefix="/admin")
api_router.include_router(admin_whatsapp.router, prefix="/admin")

# Health and status endpoints are in main.py
