"""
Seed script para poblar el catálogo inicial de Perfumes EYE.
Ejecutar desde la carpeta backend con el venv activado:
  python scripts/seed_catalog.py
"""
from __future__ import annotations

import sys
import os
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import get_engine, Base
from app.models.brand import Brand
from app.models.category import Category
from app.models.product import Product, ProductVariant, InventorySource
from sqlalchemy.orm import Session

# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")

def get_or_create(session: Session, model, filters: dict, defaults: dict):
    obj = session.query(model).filter_by(**filters).first()
    if obj:
        print(f"  [EXISTS] Ya existe: {model.__name__} {filters}")
        return obj, False
    obj = model(**{**filters, **defaults})
    session.add(obj)
    session.flush()
    print(f"  [CREATED] Creado: {model.__name__} {filters}")
    return obj, True


# ─────────────────────────────────────────────
# Datos
# ─────────────────────────────────────────────

BRANDS = [
    {"name": "Chanel",           "slug": "chanel",           "origin_type": "DESIGNER", "description": "Maison de moda y perfumería francesa fundada en 1910."},
    {"name": "Dior",             "slug": "dior",             "origin_type": "DESIGNER", "description": "Casa de alta costura francesa con una icónica línea de fragancias."},
    {"name": "Giorgio Armani",   "slug": "armani",           "origin_type": "DESIGNER", "description": "Marca italiana de lujo reconocida por sus perfumes elegantes."},
    {"name": "Versace",          "slug": "versace",          "origin_type": "DESIGNER", "description": "Icónica casa italiana conocida por su estilo audaz y fragancias intensas."},
    {"name": "Carolina Herrera", "slug": "carolina-herrera", "origin_type": "DESIGNER", "description": "Firma venezolana-estadounidense de moda y perfumería."},
]

CATEGORIES = [
    {"name": "Mujer",   "slug": "mujer",   "gender": "WOMEN", "description": "Fragancias femeninas"},
    {"name": "Hombre",  "slug": "hombre",  "gender": "MEN",   "description": "Fragancias masculinas"},
    {"name": "Unisex",  "slug": "unisex",  "gender": "UNISEX","description": "Fragancias unisex"},
]

PRODUCTS = [
    {
        "product": {
            "name": "Chanel No. 5",
            "slug": "chanel-no-5",
            "description": "El perfume más icónico del mundo. Una fragancia floral aldehídica atemporal creada en 1921.",
            "short_description": "Floral aldehídico clásico de Chanel.",
            "gender": "WOMEN",
            "olfactory_family": "Floral",
            "concentration": "Eau de Parfum",
            "top_notes": "Aldehídos, Neroli, Ylang-ylang",
            "heart_notes": "Rosa, Jazmín, Lirio de los valles",
            "base_notes": "Sándalo, Cedro, Vainilla, Almizcle",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": False,
        },
        "brand_slug": "chanel",
        "category_slug": "mujer",
        "variants": [
            {"sku": "CHAN-N5-50ML",  "name": "50ml",  "size_ml": 50,  "price_mxn": 350000, "stock_on_hand": 15, "is_default": False},
            {"sku": "CHAN-N5-100ML", "name": "100ml", "size_ml": 100, "price_mxn": 520000, "stock_on_hand": 10, "is_default": True},
        ],
    },
    {
        "product": {
            "name": "Dior Sauvage",
            "slug": "dior-sauvage",
            "description": "Una fragancia salvaje y noble inspirada en los grandes espacios del Occidente americano.",
            "short_description": "Fresco y amaderado con bergamota y ambroxan.",
            "gender": "MEN",
            "olfactory_family": "Aromático",
            "concentration": "Eau de Toilette",
            "top_notes": "Bergamota de Calabria",
            "heart_notes": "Pimienta de Sichuan, Lavanda, Geranio",
            "base_notes": "Ambroxan, Cedro, Vetiver",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": False,
        },
        "brand_slug": "dior",
        "category_slug": "hombre",
        "variants": [
            {"sku": "DIOR-SAU-60ML",  "name": "60ml",  "size_ml": 60,  "price_mxn": 280000, "stock_on_hand": 20, "is_default": False},
            {"sku": "DIOR-SAU-100ML", "name": "100ml", "size_ml": 100, "price_mxn": 380000, "stock_on_hand": 12, "is_default": True},
            {"sku": "DIOR-SAU-200ML", "name": "200ml", "size_ml": 200, "price_mxn": 560000, "stock_on_hand": 5,  "is_default": False},
        ],
    },
    {
        "product": {
            "name": "Armani Acqua di Giò",
            "slug": "armani-acqua-di-gio",
            "description": "Una fragancia acuática mediterránea que evoca la libertad del mar y la naturaleza.",
            "short_description": "Acuático marino fresco e icónico.",
            "gender": "MEN",
            "olfactory_family": "Acuático",
            "concentration": "Eau de Toilette",
            "top_notes": "Limón, Bergamota, Mandarina, Pomelo",
            "heart_notes": "Jazmín, Neroli, Rosa, Perejil marino",
            "base_notes": "Cedro, Patchouli, Almizcle blanco",
            "is_active": True,
            "is_featured": False,
            "is_new_arrival": False,
        },
        "brand_slug": "armani",
        "category_slug": "hombre",
        "variants": [
            {"sku": "ARM-ADG-50ML",  "name": "50ml",  "size_ml": 50,  "price_mxn": 190000, "stock_on_hand": 25, "is_default": False},
            {"sku": "ARM-ADG-100ML", "name": "100ml", "size_ml": 100, "price_mxn": 280000, "stock_on_hand": 18, "is_default": True},
        ],
    },
    {
        "product": {
            "name": "Versace Bright Crystal",
            "slug": "versace-bright-crystal",
            "description": "Una fragancia fresca y floral que captura el espíritu femenino con elegancia y vitalidad.",
            "short_description": "Floral frutal fresco y luminoso.",
            "gender": "WOMEN",
            "olfactory_family": "Floral",
            "concentration": "Eau de Toilette",
            "top_notes": "Granada, Yuzu, Loto",
            "heart_notes": "Magnolia, Peonía, Acebo",
            "base_notes": "Acorde ámbar, Almizcle, Caoba",
            "is_active": True,
            "is_featured": False,
            "is_new_arrival": True,
        },
        "brand_slug": "versace",
        "category_slug": "mujer",
        "variants": [
            {"sku": "VER-BC-50ML",  "name": "50ml",  "size_ml": 50,  "price_mxn": 220000, "stock_on_hand": 30, "is_default": False},
            {"sku": "VER-BC-90ML",  "name": "90ml",  "size_ml": 90,  "price_mxn": 310000, "stock_on_hand": 15, "is_default": True},
        ],
    },
    {
        "product": {
            "name": "Carolina Herrera Good Girl",
            "slug": "carolina-herrera-good-girl",
            "description": "Una fragancia que juega entre el bien y el mal. Floral y oscura, encarnada en un icónico frasco de tacón stiletto.",
            "short_description": "Floral oriental oscuro y seductor.",
            "gender": "WOMEN",
            "olfactory_family": "Oriental",
            "concentration": "Eau de Parfum",
            "top_notes": "Almendra, Café",
            "heart_notes": "Jazmín sambac, Rosa de Turquía",
            "base_notes": "Haba tonka, Cacao, Sándalo, Vetiver",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": True,
        },
        "brand_slug": "carolina-herrera",
        "category_slug": "mujer",
        "variants": [
            {"sku": "CH-GG-50ML",  "name": "50ml",  "size_ml": 50,  "price_mxn": 290000, "stock_on_hand": 20, "is_default": False},
            {"sku": "CH-GG-80ML",  "name": "80ml",  "size_ml": 80,  "price_mxn": 390000, "stock_on_hand": 10, "is_default": True},
        ],
    },
]


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def main():
    print("\n[START] Iniciando seed del catalogo de Perfumes EYE...\n")

    engine = get_engine()
    with Session(engine) as session:

        # 1. Marcas
        print("[BRANDS] Creando marcas...")
        brand_map: dict[str, Brand] = {}
        for b in BRANDS:
            brand, _ = get_or_create(
                session, Brand,
                filters={"slug": b["slug"]},
                defaults={"name": b["name"], "description": b["description"],
                          "origin_type": b["origin_type"],
                          "is_active": True, "created_at": now(), "updated_at": now()}
            )
            brand_map[b["slug"]] = brand
        session.flush()

        # 2. Categorías
        print("\n[CATEGORIES] Creando categorias...")
        category_map: dict[str, Category] = {}
        for c in CATEGORIES:
            cat, _ = get_or_create(
                session, Category,
                filters={"slug": c["slug"]},
                defaults={"name": c["name"], "gender": c["gender"],
                          "description": c["description"], "is_active": True,
                          "display_order": 0, "created_at": now(), "updated_at": now()}
            )
            category_map[c["slug"]] = cat
        session.flush()

        # 3. Productos
        print("\n[PRODUCTS] Creando productos y variantes...")
        for item in PRODUCTS:
            pd = item["product"]
            brand = brand_map[item["brand_slug"]]
            category = category_map[item["category_slug"]]

            product, created = get_or_create(
                session, Product,
                filters={"slug": pd["slug"]},
                defaults={
                    **pd,
                    "brand_id": brand.id,
                    "category_id": category.id,
                    "created_at": now(),
                    "updated_at": now(),
                }
            )

            if created:
                for v in item["variants"]:
                    variant = ProductVariant(
                        product_id=product.id,
                        sku=v["sku"],
                        name=v["name"],
                        size_ml=v["size_ml"],
                        price_mxn=v["price_mxn"],
                        compare_at_price_mxn=None,
                        inventory_source=InventorySource.OWN_STOCK,
                        stock_on_hand=v["stock_on_hand"],
                        is_tester=False,
                        is_active=True,
                        is_default=v["is_default"],
                        created_at=now(),
                        updated_at=now(),
                    )
                    session.add(variant)
                    print(f"     + Variante: {v['sku']} ({v['size_ml']}ml) — ${v['price_mxn']/100:.2f} MXN")

        session.commit()

    print("\n[OK] Seed completado exitosamente.")
    print("   Marcas:     ", len(BRANDS))
    print("   Categorias: ", len(CATEGORIES))
    print("   Productos:  ", len(PRODUCTS))
    print("\nVerifica en: http://127.0.0.1:8000/api/v1/products\n")


if __name__ == "__main__":
    main()
