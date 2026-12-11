"""Baja California Demo Catalog Seed for Perfumes EYE."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Brand,
    Category,
    Inventory,
    InventoryMovement,
    InventoryMovementType,
    InventorySource,
    Product,
    ProductImage,
    ProductVariant,
    Supplier,
)

if TYPE_CHECKING:
    pass


def _now_iso() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def _mxn_to_cents(mxn: Decimal | float | int) -> int:
    return int(Decimal(str(mxn)) * 100)


def create_suppliers(db: Session) -> dict[str, Supplier]:
    suppliers_data = [
        {
            "name": "Fragrance Wholesale MX",
            "slug": "fragrance-wholesale-mx",
            "contact_name": "Juan Pérez",
            "contact_email": "juan@fragrancewholesale.mx",
            "contact_phone": "+52 55 1234 5678",
            "address": "Av. Insurgentes Sur 123, CDMX",
            "tax_id": "FRW123456789",
            "payment_terms": "NET30",
            "currency": "MXN",
            "is_active": True,
            "is_preferred": True,
            "notes": "Main supplier for Arabian fragrances in Mexico",
        },
        {
            "name": "Designer Fragrance Distributors",
            "slug": "designer-fragrance-distributors",
            "contact_name": "María González",
            "contact_email": "maria@designerdist.mx",
            "contact_phone": "+52 55 8765 4321",
            "address": "Blvd. Manuel Ávila Camacho 45, Naucalpan, Edo. Mex.",
            "tax_id": "DFD987654321",
            "payment_terms": "NET45",
            "currency": "MXN",
            "is_active": True,
            "is_preferred": True,
            "notes": "Authorized distributor for designer fragrances",
        },
    ]

    suppliers_map = {}
    for data in suppliers_data:
        supplier = db.execute(
            select(Supplier).where(Supplier.slug == data["slug"])
        ).scalar_one_or_none()
        if not supplier:
            supplier = Supplier(**data, created_at=_now_iso(), updated_at=_now_iso())
            db.add(supplier)
            db.flush()
            print(f"  [SUCCESS] Created supplier: {supplier.name}")
        else:
            print(f"  [INFO] Supplier already exists: {supplier.name}")
        suppliers_map[data["slug"]] = supplier

    db.commit()
    return suppliers_map


def seed_brands(db: Session) -> dict[str, Brand]:
    brands_data = [
        {
            "name": "Lattafa",
            "slug": "lattafa",
            "description": "Premium Arabic perfumery from UAE.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/lattafa.png",
            "website_url": "https://lattafa.com",
        },
        {
            "name": "Afnan",
            "slug": "afnan",
            "description": "Dubai-based luxury perfume house.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/afnan.png",
            "website_url": "https://afnan.ae",
        },
        {
            "name": "Armaf",
            "slug": "armaf",
            "description": "UAE fragrance house with designer-inspired scents.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/armaf.png",
            "website_url": "https://armaf.com",
        },
        {
            "name": "Rasasi",
            "slug": "rasasi",
            "description": "Established 1979, Dubai's premium perfumery.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/rasasi.png",
            "website_url": "https://rasasi.com",
        },
        {
            "name": "Al Haramain",
            "slug": "al-haramain",
            "description": "Heritage perfume house from UAE since 1970.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/al-haramain.png",
            "website_url": "https://alharamainperfumes.com",
        },
        {
            "name": "Maison Alhambra",
            "slug": "maison-alhambra",
            "description": "Affordable luxury Arabic fragrances.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/maison-alhambra.png",
            "website_url": "https://maisonalhambra.com",
        },
        {
            "name": "Dior",
            "slug": "dior",
            "description": "Iconic French luxury house founded 1947.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/dior.png",
            "website_url": "https://dior.com",
        },
        {
            "name": "Versace",
            "slug": "versace",
            "description": "Italian luxury fashion house.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/versace.png",
            "website_url": "https://versace.com",
        },
        {
            "name": "Chanel",
            "slug": "chanel",
            "description": "Legendary French maison.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/chanel.png",
            "website_url": "https://chanel.com",
        },
        {
            "name": "Giorgio Armani",
            "slug": "giorgio-armani",
            "description": "Italian luxury fashion empire.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/giorgio-armani.png",
            "website_url": "https://armani.com",
        },
        {
            "name": "Yves Saint Laurent",
            "slug": "ysl",
            "description": "French luxury house.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/ysl.png",
            "website_url": "https://yslbeauty.com",
        },
    ]

    brands_map = {}
    for data in brands_data:
        brand = db.execute(select(Brand).where(Brand.slug == data["slug"])).scalar_one_or_none()
        if not brand:
            brand = Brand(**data, is_active=True, created_at=_now_iso(), updated_at=_now_iso())
            db.add(brand)
            db.flush()
            print(f"  [SUCCESS] Created brand: {brand.name} ({brand.origin_type})")
        else:
            print(f"  [INFO] Brand already exists: {brand.name}")
        brands_map[data["slug"]] = brand

    db.commit()
    return brands_map


def seed_categories(db: Session) -> dict[str, Category]:
    categories_data = [
        {
            "name": "Perfumería Árabe",
            "slug": "perfumeria-arabe",
            "description": "Auténticas fragancias árabes y orientales",
            "gender": "UNISEX",
            "display_order": 1,
        },
        {
            "name": "Perfumería de Diseñador",
            "slug": "perfumeria-diseno",
            "description": "Perfumes de casas de moda internacionales",
            "gender": "UNISEX",
            "display_order": 2,
        },
    ]

    categories_map = {}
    for data in categories_data:
        cat = db.execute(select(Category).where(Category.slug == data["slug"])).scalar_one_or_none()
        if not cat:
            cat = Category(**data, is_active=True, created_at=_now_iso(), updated_at=_now_iso())
            db.add(cat)
            db.flush()
            print(f"  [SUCCESS] Created category: {cat.name}")
        else:
            print(f"  [INFO] Category already exists: {cat.name}")
        categories_map[data["slug"]] = cat

    db.commit()
    return categories_map


def seed_products(
    db: Session,
    brands_map: dict[str, Brand],
    categories_map: dict[str, Category],
    suppliers_map: dict[str, Supplier],
) -> dict[str, Product]:
    """Seed 11 products (6 Arabian + 5 Designer) with variants, inventory, and movements."""
    now = _now_iso()

    products_data = [
        # ARABIAN (6)
        {
            "brand": "lattafa",
            "cat": "perfumeria-arabe",
            "name": "Khamrah",
            "slug": "lattafa-khamrah",
            "desc": "Especiada dulce cálida.",
            "short": "Especiada gourmand",
            "gender": "UNISEX",
            "family": "Spicy Gourmand",
            "conc": "Eau de Parfum",
            "top": "Canela, Nuez moscada, Bergamota",
            "heart": "Dátiles, Praliné, Tubérusa, Mahonial",
            "base": "Vainilla, Benjuí, Haba tonka, Ámbar, Madera de oud",
            "feat": False,
            "new": True,
            "var": [
                {
                    "name": "100 ml",
                    "ml": 100,
                    "price": 890.00,
                    "src": InventorySource.OWN_STOCK,
                    "stock": 5,
                    "lt": 0,
                    "cost": 540.00,
                    "batch": "LT-KHM-2026-01",
                    "sup": None,
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/lattafa-khamrah-1.jpg"],
        },
        {
            "brand": "afnan",
            "cat": "perfumeria-arabe",
            "name": "Supremacy Not Only Intense",
            "slug": "afnan-supremacy-not-only-intense",
            "desc": "Fragancia unisex intensa y sofisticada.",
            "short": "Floral amaderado intenso unisex",
            "gender": "UNISEX",
            "family": "Floral Woody Musk",
            "conc": "Eau de Parfum",
            "top": "Bergamota, Manzana, Pimienta rosa",
            "heart": "Rosa, Jazmín, Lirio de los valles",
            "base": "Pachulí, Ámbar, Vainilla, Musgo de roble, Almizcle",
            "feat": True,
            "new": False,
            "var": [
                {
                    "name": "100 ml",
                    "ml": 100,
                    "price": 1350.00,
                    "src": InventorySource.OWN_STOCK,
                    "stock": 5,
                    "lt": 0,
                    "cost": 860.00,
                    "batch": "AF-SNOI-2026-04",
                    "sup": None,
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/afnan-supremacy-1.jpg"],
        },
        {
            "brand": "armaf",
            "cat": "perfumeria-arabe",
            "name": "Club de Nuit Intense Man",
            "slug": "armaf-club-nuit-intense-man",
            "desc": "El clásico inspirado en Creed Aventus.",
            "short": "Inspirado en Aventus: piña, abedul, vainilla, ámbar",
            "gender": "MEN",
            "family": "Fruity Chypre",
            "conc": "Eau de Toilette",
            "top": "Piña, Bergamota, Grosella negra, Manzana, Limón",
            "heart": "Rosa, Jazmín, Pachulí, Abedul",
            "base": "Vainilla, Ámbar, Musgo de roble, Almizcle",
            "feat": True,
            "new": False,
            "var": [
                {
                    "name": "105 ml",
                    "ml": 105,
                    "price": 920.00,
                    "src": InventorySource.OWN_STOCK,
                    "stock": 5,
                    "lt": 0,
                    "cost": 560.00,
                    "batch": "AR-CDNIM-2026-02",
                    "sup": None,
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/armaf-cdin-1.jpg"],
        },
        {
            "brand": "rasasi",
            "cat": "perfumeria-arabe",
            "name": "Hawas for Him",
            "slug": "rasasi-hawas-for-him",
            "desc": "Acuática aromática masculina.",
            "short": "Acuática aromática con manzana, pachulí, oud y ámbar",
            "gender": "MEN",
            "family": "Aquatic Woody",
            "conc": "Eau de Parfum",
            "top": "Manzana, Bergamota, Limón, Canela",
            "heart": "Pachulí, Lavanda, Geranio, Sándalo",
            "base": "Ámbar, Almizcle, Madera de oud, Vainilla, Musgo de roble",
            "feat": True,
            "new": False,
            "var": [
                {
                    "name": "100 ml",
                    "ml": 100,
                    "price": 1180.00,
                    "src": InventorySource.SUPPLIER_STOCK,
                    "stock": 5,
                    "lt": 3,
                    "cost": 740.00,
                    "batch": "RS-HWS-2026-03",
                    "sup": "fragrance-wholesale-mx",
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/rasasi-hawas-1.jpg"],
        },
        {
            "brand": "al-haramain",
            "cat": "perfumeria-arabe",
            "name": "Amber Oud Gold Edition",
            "slug": "al-haramain-amber-oud-gold-edition",
            "desc": "Lujo oriental con ámbar, oud y especias doradas.",
            "short": "Oriental premium con ámbar, oud y especias",
            "gender": "UNISEX",
            "family": "Oriental Woody",
            "conc": "Eau de Parfum",
            "top": "Bergamota, Limón, Naranja, Azafrán",
            "heart": "Rosa, Jazmín, Violeta, Canela",
            "base": "Ámbar, Oud, Vainilla, Pachulí, Almizcle, Madera de sándalo",
            "feat": False,
            "new": True,
            "var": [
                {
                    "name": "120 ml",
                    "ml": 120,
                    "price": 1420.00,
                    "src": InventorySource.SUPPLIER_STOCK,
                    "stock": 5,
                    "lt": 4,
                    "cost": 910.00,
                    "batch": "AH-AOG-2026-01",
                    "sup": "fragrance-wholesale-mx",
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/alharamain-amber-oud-1.jpg"],
        },
        {
            "brand": "maison-alhambra",
            "cat": "perfumeria-arabe",
            "name": "Kismet Angel",
            "slug": "maison-alhambra-kismet-angel",
            "desc": "Floral gourmand celestial.",
            "short": "Floral gourmand con rosa, vainilla y tonka",
            "gender": "WOMEN",
            "family": "Floral Fruity Gourmand",
            "conc": "Eau de Parfum",
            "top": "Bergamota, Pera, Frambuesa",
            "heart": "Rosa, Jazmín, Heliotropo, Almendra",
            "base": "Vainilla, Haba tonka, Almizcle, Ámbar, Caramelo",
            "feat": False,
            "new": True,
            "var": [
                {
                    "name": "100 ml",
                    "ml": 100,
                    "price": 680.00,
                    "src": InventorySource.OWN_STOCK,
                    "stock": 5,
                    "lt": 0,
                    "cost": 390.00,
                    "batch": "MA-KSA-2026-05",
                    "sup": None,
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/alhambra-kismet-1.jpg"],
        },
        # DESIGNER (5)
        {
            "brand": "dior",
            "cat": "perfumeria-diseno",
            "name": "Sauvage",
            "slug": "dior-sauvage",
            "desc": "La icónica fragancia masculina fresca y amaderada.",
            "short": "Fresca amaderada: bergamota, pimienta, ambroxan, cedro",
            "gender": "MEN",
            "family": "Aromatic Fougère",
            "conc": "Eau de Parfum",
            "top": "Bergamota de Calabria, Pimienta de Sichuan",
            "heart": "Lavanda, Pimienta rosa, Vetiver, Geranio, Pachulí",
            "base": "Ambroxan, Cedro, Labdanum",
            "feat": True,
            "new": False,
            "var": [
                {
                    "name": "100 ml",
                    "ml": 100,
                    "price": 2650.00,
                    "src": InventorySource.OWN_STOCK,
                    "stock": 5,
                    "lt": 0,
                    "cost": 1820.00,
                    "batch": "DR-SVG-EDP-8841",
                    "sup": None,
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/dior-sauvage-1.jpg"],
        },
        {
            "brand": "versace",
            "cat": "perfumeria-diseno",
            "name": "Eros Flame",
            "slug": "versace-eros-flame",
            "desc": "Intensa y apasionada.",
            "short": "Oriental fougère: menta, naranja, rosa, vainilla, tonka",
            "gender": "MEN",
            "family": "Oriental Fougère",
            "conc": "Eau de Parfum",
            "top": "Menta, Naranja sanguina, Mandarina, Pimienta negra",
            "heart": "Rosa, Geranio, Pimienta, Haba tonka",
            "base": "Vainilla, Haba tonka, Sándalo, Cedro, Musgo de roble",
            "feat": True,
            "new": False,
            "var": [
                {
                    "name": "100 ml",
                    "ml": 100,
                    "price": 1790.00,
                    "src": InventorySource.OWN_STOCK,
                    "stock": 5,
                    "lt": 0,
                    "cost": 1180.00,
                    "batch": "VS-EFL-2026-09",
                    "sup": None,
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/versace-eros-flame-1.jpg"],
        },
        {
            "brand": "chanel",
            "cat": "perfumeria-diseno",
            "name": "Bleu de Chanel",
            "slug": "chanel-bleu-de-chanel",
            "desc": "Elegante y atemporal.",
            "short": "Aromática amaderada: limón, menta, jengibre, incienso, cedro",
            "gender": "MEN",
            "family": "Woody Aromatic",
            "conc": "Eau de Parfum",
            "top": "Limón, Menta, Pimienta rosa, Pomelo",
            "heart": "Jengibre, Nuez moscada, Jazmín, Melón",
            "base": "Incienso, Vetiver, Cedro, Sándalo, Pachulí, Labdanum, Almizcle blanco",
            "feat": True,
            "new": False,
            "var": [
                {
                    "name": "100 ml",
                    "ml": 100,
                    "price": 3150.00,
                    "src": InventorySource.SUPPLIER_STOCK,
                    "stock": 5,
                    "lt": 3,
                    "cost": 2240.00,
                    "batch": "CH-BDC-EDP-7712",
                    "sup": "designer-fragrance-distributors",
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/chanel-bleu-1.jpg"],
        },
        {
            "brand": "giorgio-armani",
            "cat": "perfumeria-diseno",
            "name": "Acqua di Giò Parfum",
            "slug": "giorgio-armani-acqua-di-gio-parfum",
            "desc": "El clásico acuático marino reinventado.",
            "short": "Acuático marino intenso: notas marinas, bergamota, jazmín, almizcle",
            "gender": "MEN",
            "family": "Aquatic Aromatic",
            "conc": "Eau de Parfum",
            "top": "Notas marinas, Bergamota, Lima, Mandarina, Naranja",
            "heart": "Jazmín, Romero, Ciclamen, Melocotón, Fresia, Higuera",
            "base": "Almizcle blanco, Cedro, Pachulí, Ámbar, Musgo de roble",
            "feat": False,
            "new": True,
            "var": [
                {
                    "name": "100 ml",
                    "ml": 100,
                    "price": 2480.00,
                    "src": InventorySource.OWN_STOCK,
                    "stock": 5,
                    "lt": 0,
                    "cost": 1690.00,
                    "batch": "GA-ADGP-2026-07",
                    "sup": None,
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/armani-acqua-di-gio-parfum-1.jpg"],
        },
        {
            "brand": "ysl",
            "cat": "perfumeria-diseno",
            "name": "Y Eau de Parfum",
            "slug": "ysl-y-eau-de-parfum",
            "desc": "Moderno y audaz.",
            "short": "Aromática fougère: bergamota, jengibre, salvia, vetiver, tonka",
            "gender": "MEN",
            "family": "Aromatic Fougère",
            "conc": "Eau de Parfum",
            "top": "Bergamota, Jengibre, Manzana",
            "heart": "Salvia, Enebro, Geranio",
            "base": "Vetiver, Cedro, Haba tonka, Ámbar gris, Olíbano",
            "feat": True,
            "new": False,
            "var": [
                {
                    "name": "100 ml",
                    "ml": 100,
                    "price": 2390.00,
                    "src": InventorySource.SUPPLIER_STOCK,
                    "stock": 5,
                    "lt": 3,
                    "cost": 1620.00,
                    "batch": "YSL-YEDP-2026-06",
                    "sup": "designer-fragrance-distributors",
                    "def": True,
                }
            ],
            "img": ["https://example.com/images/ysl-y-edp-1.jpg"],
        },
    ]

    products_map = {}
    for pdata in products_data:
        brand = brands_map[pdata["brand"]]
        category = categories_map[pdata["cat"]]

        product = db.execute(
            select(Product).where(Product.slug == pdata["slug"])
        ).scalar_one_or_none()
        if not product:
            product = Product(
                name=pdata["name"],
                slug=pdata["slug"],
                description=pdata["desc"],
                short_description=pdata["short"],
                brand_id=brand.id,
                category_id=category.id,
                gender=pdata["gender"],
                olfactory_family=pdata["family"],
                concentration=pdata["conc"],
                top_notes=pdata["top"],
                heart_notes=pdata["heart"],
                base_notes=pdata["base"],
                is_active=True,
                is_featured=pdata["feat"],
                is_new_arrival=pdata["new"],
                created_at=now,
                updated_at=now,
            )
            db.add(product)
            db.flush()
            print(f"  [SUCCESS] Created product: {product.name} ({brand.name})")
        else:
            print(f"  [INFO] Product already exists: {product.name}")
        products_map[pdata["slug"]] = product

        for vdata in pdata["var"]:
            sku = f"{brand.slug.upper()[:4]}-{product.slug.upper().replace('-', '')[:8]}-{vdata['ml']}ML"
            variant = db.execute(
                select(ProductVariant).where(ProductVariant.sku == sku)
            ).scalar_one_or_none()
            supplier = suppliers_map.get(vdata["sup"]) if vdata["sup"] else None

            if not variant:
                variant = ProductVariant(
                    product_id=product.id,
                    sku=sku,
                    name=vdata["name"],
                    size_ml=vdata["ml"],
                    price_mxn=_mxn_to_cents(vdata["price"]),
                    compare_at_price_mxn=_mxn_to_cents(
                        Decimal(str(vdata["price"])) * Decimal("1.3")
                    ),
                    inventory_source=vdata["src"],
                    stock_on_hand=vdata["stock"],
                    lead_time_days=vdata["lt"],
                    supplier_id=supplier.id if supplier else None,
                    unit_cost_mxn=_mxn_to_cents(vdata["cost"]) if vdata["cost"] else None,
                    batch_code=vdata["batch"],
                    is_active=True,
                    is_default=vdata["def"],
                    created_at=now,
                    updated_at=now,
                )
                db.add(variant)
                db.flush()

                inv = Inventory(
                    variant_id=variant.id,
                    stock_on_hand=vdata["stock"],
                    reserved_quantity=0,
                    available_quantity=vdata["stock"],
                    reorder_point=5,
                    reorder_quantity=10,
                    is_tracked=True,
                    allow_backorder=vdata["src"] != InventorySource.OWN_STOCK,
                    supplier_sku=sku if supplier else None,
                    supplier_lead_time_days=vdata["lt"],
                    warehouse_location="BC-WH-01"
                    if vdata["src"] == InventorySource.OWN_STOCK
                    else "SUPPLIER-WH",
                    created_at=now,
                    updated_at=now,
                    last_counted_at=now,
                )
                db.add(inv)

                mov = InventoryMovement(
                    variant_id=variant.id,
                    movement_type=InventoryMovementType.INBOUND,
                    quantity_delta=vdata["stock"],
                    stock_before=0,
                    stock_after=vdata["stock"],
                    unit_cost_mxn=_mxn_to_cents(vdata["cost"]) if vdata["cost"] else None,
                    batch_code=vdata["batch"],
                    supplier_id=supplier.id if supplier else None,
                    reference_number=f"DEMO-SEED-{sku}",
                    notes="Initial demo seed for Baja California",
                    is_reconciled=True,
                    created_at=now,
                )
                db.add(mov)
                print(
                    f"    Variant: {sku} | {vdata['src'].value} | {vdata['stock']} units | {vdata['cost']} MXN | {vdata['batch']}"
                )

        for i, img_url in enumerate(pdata["img"]):
            img = db.execute(
                select(ProductImage).where(
                    ProductImage.product_id == product.id, ProductImage.url == img_url
                )
            ).scalar_one_or_none()
            if not img:
                img = ProductImage(
                    product_id=product.id,
                    url=img_url,
                    alt_text=pdata["name"],
                    display_order=i,
                    is_primary=(i == 0),
                    created_at=now,
                )
                db.add(img)

    db.commit()
    return products_map


def export_json_fixture(
    products_map: dict[str, Product],
    brands_map: dict[str, Brand],
    categories_map: dict[str, Category],
) -> None:
    """Export complete catalog to JSON fixture for frontend consumption."""
    import json
    from pathlib import Path

    json_path = Path("app/data/baja_california_demo_catalog.json")
    json_path.parent.mkdir(parents=True, exist_ok=True)

    fixture = {
        "metadata": {
            "name": "Baja California Demo Catalog",
            "region": "Baja California, Mexico",
            "currency": "MXN",
            "timezone": "America/Mexico_City",
            "seeded_at": _now_iso(),
            "total_products": len(products_map),
            "total_brands": len(brands_map),
            "spec_version": "1.0",
        },
        "brands": [
            {"name": b.name, "slug": b.slug, "origin_type": b.origin_type}
            for b in brands_map.values()
        ],
        "categories": [{"name": c.name, "slug": c.slug} for c in categories_map.values()],
        "products": [],
    }

    for p in products_map.values():
        vars_data = []
        for v in p.variants:
            vars_data.append(
                {
                    "sku": v.sku,
                    "name": v.name,
                    "size_ml": v.size_ml,
                    "price_mxn": v.price_mxn / 100,
                    "inventory_source": v.inventory_source.value,
                    "stock_on_hand": v.stock_on_hand,
                    "lead_time_days": v.lead_time_days,
                    "unit_cost_mxn": v.unit_cost_mxn / 100 if v.unit_cost_mxn else None,
                    "batch_code": v.batch_code,
                }
            )
        fixture["products"].append(
            {
                "name": p.name,
                "slug": p.slug,
                "brand": p.brand.name,
                "category": p.category.name if p.category else None,
                "gender": p.gender,
                "olfactory_family": p.olfactory_family,
                "concentration": p.concentration,
                "variants": vars_data,
            }
        )

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(fixture, f, indent=2, ensure_ascii=False)

    print(f"\n[SUCCESS] JSON fixture exported to: {json_path}")


def main() -> None:
    """Main entry point for demo catalog seeding."""
    from sqlalchemy.orm import Session

    from app.db.session import get_engine

    print("=" * 70)
    print("Baja California Demo Catalog Seed for Perfumes EYE")
    print("=" * 70)

    engine = get_engine()
    with Session(engine) as db:
        print("\n[1/4] Creating suppliers...")
        suppliers_map = create_suppliers(db)

        print("\n[2/4] Seeding brands...")
        brands_map = seed_brands(db)

        print("\n[3/4] Seeding categories...")
        categories_map = seed_categories(db)

        print("\n[4/4] Seeding products (11 fragrances, 5 units each)...")
        products_map = seed_products(db, brands_map, categories_map, suppliers_map)

        # Export JSON fixture
        export_json_fixture(products_map, brands_map, categories_map)

        # Summary
        total_variants = sum(len(p.variants) for p in products_map.values())
        own_stock = sum(
            1
            for p in products_map.values()
            for v in p.variants
            if v.inventory_source == InventorySource.OWN_STOCK
        )
        supplier_stock = sum(
            1
            for p in products_map.values()
            for v in p.variants
            if v.inventory_source == InventorySource.SUPPLIER_STOCK
        )
        made_to_order = sum(
            1
            for p in products_map.values()
            for v in p.variants
            if v.inventory_source == InventorySource.MADE_TO_ORDER
        )
        total_units = sum(v.stock_on_hand for p in products_map.values() for v in p.variants)

        print("\n" + "=" * 70)
        print("[SUCCESS] Baja California Demo Catalog Seed Completed!")
        print("=" * 70)
        print(f"  Brands: {len(brands_map)} (6 Arabian + 5 Designer)")
        print(f"  Categories: {len(categories_map)}")
        print(f"  Products: {len(products_map)} (11 total)")
        print(f"  Variants: {total_variants}")
        print(f"    - OWN_STOCK: {own_stock}")
        print(f"    - SUPPLIER_STOCK: {supplier_stock}")
        print(f"    - MADE_TO_ORDER: {made_to_order}")
        print(f"  Total units (stock_on_hand): {total_units} (5 per variant)")
        print("=" * 70)


if __name__ == "__main__":
    main()
