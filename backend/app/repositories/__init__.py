from app.repositories.brand import BrandRepository
from app.repositories.cart import CartRepository
from app.repositories.category import CategoryRepository
from app.repositories.inventory_movement import InventoryMovementRepository
from app.repositories.product import ProductRepository
from app.repositories.supplier import SupplierRepository
from app.repositories.whatsapp_repository import WhatsAppRepository

__all__ = [
    "BrandRepository",
    "CartRepository",
    "CategoryRepository",
    "ProductRepository",
    "SupplierRepository",
    "InventoryMovementRepository",
    "WhatsAppRepository",
]
