"""
Idempotent catalog seed for Perfumes EYE.
Seeds authentic Arabian and Designer brands with realistic products, variants, and inventory.
Run with: python -m app.db.seed_catalog
"""

from datetime import datetime

from sqlalchemy.orm import Session

from app.db.session import get_session_local
from app.models import (
    Brand,
    Category,
    Inventory,
    InventorySource,
    Product,
    ProductImage,
    ProductVariant,
)


def get_iso_now() -> str:
    return datetime.utcnow().isoformat() + "Z"


def seed_brands(db: Session) -> dict[str, Brand]:
    """Seed brands and return a map of slug -> Brand."""
    brands_data = [
        # Arabian Brands
        {
            "name": "Lattafa",
            "slug": "lattafa",
            "description": "Premium Arabic perfumery from UAE, known for high-quality affordable luxury fragrances.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/lattafa.png",
            "website_url": "https://lattafa.com",
        },
        {
            "name": "Afnan",
            "slug": "afnan",
            "description": "Dubai-based luxury perfume house creating sophisticated oriental and modern fragrances.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/afnan.png",
            "website_url": "https://afnan.ae",
        },
        {
            "name": "Armaf",
            "slug": "armaf",
            "description": "UAE fragrance house offering designer-inspired scents at accessible prices.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/armaf.png",
            "website_url": "https://armaf.com",
        },
        {
            "name": "Rasasi",
            "slug": "rasasi",
            "description": "Established 1979, Dubai's premium perfumery blending traditional Arabian artistry with modern elegance.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/rasasi.png",
            "website_url": "https://rasasi.com",
        },
        {
            "name": "Maison Alhambra",
            "slug": "maison-alhambra",
            "description": "Affordable luxury Arabic fragrances inspired by niche and designer masterpieces.",
            "origin_type": "ARABIAN",
            "logo_url": "https://example.com/logos/maison-alhambra.png",
            "website_url": "https://maisonalhambra.com",
        },
        # Designer Brands
        {
            "name": "Dior",
            "slug": "dior",
            "description": "Iconic French luxury house founded 1947, renowned for haute couture and legendary fragrances.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/dior.png",
            "website_url": "https://dior.com",
        },
        {
            "name": "Versace",
            "slug": "versace",
            "description": "Italian luxury fashion house founded by Gianni Versace, famous for bold, glamorous fragrances.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/versace.png",
            "website_url": "https://versace.com",
        },
        {
            "name": "Chanel",
            "slug": "chanel",
            "description": "Legendary French maison founded by Gabrielle Chanel, creator of the world's most iconic perfume No.5.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/chanel.png",
            "website_url": "https://chanel.com",
        },
        {
            "name": "Giorgio Armani",
            "slug": "giorgio-armani",
            "description": "Italian luxury fashion empire known for timeless elegance and sophisticated aquatic fragrances.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/giorgio-armani.png",
            "website_url": "https://armani.com",
        },
        {
            "name": "Yves Saint Laurent",
            "slug": "ysl",
            "description": "French luxury house redefining modern femininity and masculinity through bold, sensual fragrances.",
            "origin_type": "DESIGNER",
            "logo_url": "https://example.com/logos/ysl.png",
            "website_url": "https://yslbeauty.com",
        },
    ]

    brands_map = {}
    for data in brands_data:
        brand = db.query(Brand).filter(Brand.slug == data["slug"]).first()
        if not brand:
            brand = Brand(
                **data,
                is_active=True,
                created_at=get_iso_now(),
                updated_at=get_iso_now(),
            )
            db.add(brand)
            db.flush()
        brands_map[data["slug"]] = brand

    db.commit()
    return brands_map


def seed_categories(db: Session) -> dict[str, Category]:
    """Seed categories and return a map of slug -> Category."""
    categories_data = [
        # Parent categories
        {
            "name": "Fragancias Árabes",
            "slug": "fragancias-arabes",
            "description": "Auténticas fragancias árabes y orientales",
            "gender": "UNISEX",
            "display_order": 1,
        },
        {
            "name": "Fragancias de Diseñador",
            "slug": "fragancias-diseno",
            "description": "Perfumes de casas de moda internacionales",
            "gender": "UNISEX",
            "display_order": 2,
        },
        # Subcategories - Arabian
        {
            "name": "Oriental Amaderadas",
            "slug": "oriental-amaderadas",
            "description": "Notas cálidas de madera, ámbar y especias",
            "parent_slug": "fragancias-arabes",
            "gender": "UNISEX",
            "display_order": 1,
        },
        {
            "name": "Florales Árabes",
            "slug": "florales-arabes",
            "description": "Rosa, jazmín, azahar con toques orientales",
            "parent_slug": "fragencias-arabes",
            "gender": "WOMEN",
            "display_order": 2,
        },
        {
            "name": "Cítricas y Frescas",
            "slug": "citricas-frescas",
            "description": "Frescura mediterránea con limón, bergamota",
            "parent_slug": "fragancias-arabes",
            "gender": "MEN",
            "display_order": 3,
        },
        {
            "name": "Dulces y Gourmand",
            "slug": "dulces-gourmand",
            "description": "Vainilla, caramelo, frutos secos, miel",
            "parent_slug": "fragancias-arabes",
            "gender": "WOMEN",
            "display_order": 4,
        },
        # Subcategories - Designer
        {
            "name": "Clásicos Atemporales",
            "slug": "clasicos-atemporales",
            "description": "Iconos de la perfumería mundial",
            "parent_slug": "fragancias-diseno",
            "gender": "UNISEX",
            "display_order": 1,
        },
        {
            "name": "Novedades 2024",
            "slug": "novedades-2024",
            "description": "Lanzamientos recientes de casas de moda",
            "parent_slug": "fragancias-diseno",
            "gender": "UNISEX",
            "display_order": 2,
        },
        {
            "name": "Exclusivas y Nicho",
            "slug": "exclusivas-nicho",
            "description": "Líneas privadas y ediciones limitadas",
            "parent_slug": "fragancias-diseno",
            "gender": "UNISEX",
            "display_order": 3,
        },
    ]

    categories_map = {}
    # First pass: create parents
    for data in categories_data:
        if "parent_slug" not in data:
            cat = db.query(Category).filter(Category.slug == data["slug"]).first()
            if not cat:
                cat = Category(
                    name=data["name"],
                    slug=data["slug"],
                    description=data["description"],
                    gender=data["gender"],
                    display_order=data["display_order"],
                    is_active=True,
                    created_at=get_iso_now(),
                    updated_at=get_iso_now(),
                )
                db.add(cat)
                db.flush()
            categories_map[data["slug"]] = cat

    # Second pass: create children
    for data in categories_data:
        if "parent_slug" in data:
            parent = categories_map.get(data["parent_slug"])
            cat = db.query(Category).filter(Category.slug == data["slug"]).first()
            if not cat:
                cat = Category(
                    name=data["name"],
                    slug=data["slug"],
                    description=data["description"],
                    parent_id=parent.id if parent else None,
                    gender=data["gender"],
                    display_order=data["display_order"],
                    is_active=True,
                    created_at=get_iso_now(),
                    updated_at=get_iso_now(),
                )
                db.add(cat)
                db.flush()
            categories_map[data["slug"]] = cat

    db.commit()
    return categories_map


# test append


def seed_products(
    db: Session, brands: dict[str, Brand], categories: dict[str, Category]
) -> dict[str, Product]:
    """Seed products with variants, images, and inventory."""
    now = get_iso_now()

    products_data = [
        {
            "brand_slug": "lattafa",
            "category_slug": "oriental-amaderadas",
            "name": "Lattafa Asad",
            "slug": "lattafa-asad",
            "description": "Una fragancia oriental amaderada poderosa y sofisticada. Notas de vainilla, �mbar, tabaco y madera de oud crean una estela magn�tica y duradera.",
            "short_description": "Oriental amaderada con vainilla, �mbar, tabaco y oud",
            "gender": "MEN",
            "olfactory_family": "Oriental Woody",
            "concentration": "EDP",
            "top_notes": "Bergamota, Pimienta negra, Pi�a",
            "heart_notes": "Caf�, Jazm�n, Pachul�",
            "base_notes": "Vainilla, �mbar, Tabaco, Madera de oud, Almizcle",
            "is_featured": True,
            "is_new_arrival": False,
            "variants": [
                {
                    "name": "50 ml",
                    "size_ml": 50,
                    "price_mxn": 129900,
                    "compare_at_price_mxn": 159900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 45,
                    "is_default": True,
                },
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 189900,
                    "compare_at_price_mxn": 229900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 32,
                    "is_default": False,
                },
                {
                    "name": "Decant 10 ml",
                    "size_ml": 10,
                    "price_mxn": 34900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 120,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/lattafa-asad-1.jpg",
                    "alt_text": "Lattafa Asad 100ml frasco dorado",
                    "is_primary": True,
                },
                {
                    "url": "https://example.com/images/lattafa-asad-2.jpg",
                    "alt_text": "Lattafa Asad caja y presentaci�n",
                    "is_primary": False,
                },
            ],
        },
        {
            "brand_slug": "lattafa",
            "category_slug": "dulces-gourmand",
            "name": "Lattafa Yara",
            "slug": "lattafa-yara",
            "description": "Fragancia femenina dulce y envolvente. Notas de frutas tropicales, vainilla cremosa y almizcle blanco. Perfecta para el d�a a d�a con una estela adictiva.",
            "short_description": "Gourmand tropical con vainilla, frutas y almizcle",
            "gender": "WOMEN",
            "olfactory_family": "Floral Fruity Gourmand",
            "concentration": "EDP",
            "top_notes": "Mandarina, Grosella negra, Lichi",
            "heart_notes": "Jazm�n, Rosa, Heliotropo",
            "base_notes": "Vainilla, Almizcle blanco, �mbar, Caramelo",
            "is_featured": True,
            "is_new_arrival": True,
            "variants": [
                {
                    "name": "50 ml",
                    "size_ml": 50,
                    "price_mxn": 119900,
                    "compare_at_price_mxn": 149900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 38,
                    "is_default": True,
                },
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 169900,
                    "compare_at_price_mxn": 209900,
                    "inventory_source": InventorySource.SUPPLIER_STOCK,
                    "stock_on_hand": 15,
                    "lead_time_days": 7,
                    "is_default": False,
                },
                {
                    "name": "Decant 10 ml",
                    "size_ml": 10,
                    "price_mxn": 29900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 85,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/lattafa-yara-1.jpg",
                    "alt_text": "Lattafa Yara frasco rosa",
                    "is_primary": True,
                },
            ],
        },
        {
            "brand_slug": "lattafa",
            "category_slug": "citricas-frescas",
            "name": "Lattafa Khamrah",
            "slug": "lattafa-khamrah",
            "description": "Especiada, dulce y c�lida. Una apertura de canela y nuez moscada evoluciona a un coraz�n de d�tiles y pralin�, sobre una base de vainilla, benju� y haba tonka.",
            "short_description": "Especiada gourmand con canela, d�tiles, vainilla y tonka",
            "gender": "UNISEX",
            "olfactory_family": "Spicy Gourmand",
            "concentration": "EDP",
            "top_notes": "Canela, Nuez moscada, Bergamota",
            "heart_notes": "D�tiles, Pralin�, Tub�rusa, Mahonial",
            "base_notes": "Vainilla, Benju�, Haba tonka, �mbar, Madera de oud",
            "is_featured": False,
            "is_new_arrival": True,
            "variants": [
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 179900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 28,
                    "is_default": True,
                },
                {
                    "name": "Decant 10 ml",
                    "size_ml": 10,
                    "price_mxn": 32900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 95,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/lattafa-khamrah-1.jpg",
                    "alt_text": "Lattafa Khamrah frasco �mbar",
                    "is_primary": True,
                },
            ],
        },
        # AFNAN
        {
            "brand_slug": "afnan",
            "category_slug": "oriental-amaderadas",
            "name": "Afnan 9PM",
            "slug": "afnan-9pm",
            "description": "Inspirado en Ultra Male. Dulce, fresco y masculino. Bergamota, lavanda y menta en apertura; canela y comino en coraz�n; vainilla, �mbar y pachul� en base.",
            "short_description": "Dulce-fresco masculino con lavanda, canela y vainilla",
            "gender": "MEN",
            "olfactory_family": "Aromatic Sweet",
            "concentration": "EDP",
            "top_notes": "Bergamota, Lavanda, Menta, Cardamomo",
            "heart_notes": "Canela, Comino, Flor de azahar",
            "base_notes": "Vainilla, �mbar, Pachul�, Cedro, Almizcle",
            "is_featured": True,
            "is_new_arrival": False,
            "variants": [
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 189900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 42,
                    "is_default": True,
                },
                {
                    "name": "Decant 10 ml",
                    "size_ml": 10,
                    "price_mxn": 34900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 110,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/afnan-9pm-1.jpg",
                    "alt_text": "Afnan 9PM frasco azul oscuro",
                    "is_primary": True,
                },
            ],
        },
        {
            "brand_slug": "afnan",
            "category_slug": "florales-arabes",
            "name": "Afnan Supremacy Not Only Intense",
            "slug": "afnan-supremacy-not-only-intense",
            "description": "Fragancia unisex intensa y sofisticada. Bergamota, manzana y pimienta rosa; rosa, jazm�n y lirio; pachul�, �mbar, vainilla y musgo de roble.",
            "short_description": "Floral amaderado intenso unisex",
            "gender": "UNISEX",
            "olfactory_family": "Floral Woody Musk",
            "concentration": "EDP",
            "top_notes": "Bergamota, Manzana, Pimienta rosa",
            "heart_notes": "Rosa, Jazm�n, Lirio de los valles",
            "base_notes": "Pachul�, �mbar, Vainilla, Musgo de roble, Almizcle",
            "is_featured": False,
            "is_new_arrival": True,
            "variants": [
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 219900,
                    "inventory_source": InventorySource.SUPPLIER_STOCK,
                    "stock_on_hand": 12,
                    "lead_time_days": 10,
                    "is_default": True,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/afnan-supremacy-1.jpg",
                    "alt_text": "Afnan Supremacy frasco plateado",
                    "is_primary": True,
                },
            ],
        },
        # ARMAF
        {
            "brand_slug": "armaf",
            "category_slug": "citricas-frescas",
            "name": "Armaf Club de Nuit Intense Man",
            "slug": "armaf-club-nuit-intense-man",
            "description": "El cl�sico inspirado en Creed Aventus. Pi�a, bergamota, grosella negra y manzana; rosa, jazm�n y pachul�; vainilla, �mbar, musgo de roble y abedul.",
            "short_description": "Inspirado en Aventus: pi�a, abedul, vainilla, �mbar",
            "gender": "MEN",
            "olfactory_family": "Fruity Chypre",
            "concentration": "EDP",
            "top_notes": "Pi�a, Bergamota, Grosella negra, Manzana, Lim�n",
            "heart_notes": "Rosa, Jazm�n, Pachul�, Abedul",
            "base_notes": "Vainilla, �mbar, Musgo de roble, Almizcle",
            "is_featured": True,
            "is_new_arrival": False,
            "variants": [
                {
                    "name": "105 ml",
                    "size_ml": 105,
                    "price_mxn": 159900,
                    "compare_at_price_mxn": 199900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 55,
                    "is_default": True,
                },
                {
                    "name": "Decant 10 ml",
                    "size_ml": 10,
                    "price_mxn": 29900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 150,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/armaf-cdin-1.jpg",
                    "alt_text": "Armaf Club de Nuit Intense Man frasco negro",
                    "is_primary": True,
                },
            ],
        },
        # RASASI
        {
            "brand_slug": "rasasi",
            "category_slug": "oriental-amaderadas",
            "name": "Rasasi Hawas",
            "slug": "rasasi-hawas",
            "description": "Acu�tica arom�tica masculina. Manzana, bergamota, lim�n y canela; pachul�, lavanda y geranio; �mbar, almizcle, madera de oud y vainilla.",
            "short_description": "Acu�tica arom�tica con manzana, pachul�, oud y �mbar",
            "gender": "MEN",
            "olfactory_family": "Aquatic Woody",
            "concentration": "EDP",
            "top_notes": "Manzana, Bergamota, Lim�n, Canela",
            "heart_notes": "Pachul�, Lavanda, Geranio, S�ndalo",
            "base_notes": "�mbar, Almizcle, Madera de oud, Vainilla, Musgo de roble",
            "is_featured": True,
            "is_new_arrival": False,
            "variants": [
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 229900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 30,
                    "is_default": True,
                },
                {
                    "name": "50 ml",
                    "size_ml": 50,
                    "price_mxn": 149900,
                    "inventory_source": InventorySource.SUPPLIER_STOCK,
                    "stock_on_hand": 18,
                    "lead_time_days": 14,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/rasasi-hawas-1.jpg",
                    "alt_text": "Rasasi Hawas frasco azul degradado",
                    "is_primary": True,
                },
            ],
        },
        # MAISON ALHAMBRA
        {
            "brand_slug": "maison-alhambra",
            "category_slug": "dulces-gourmand",
            "name": "Maison Alhambra Jorge Lee",
            "slug": "maison-alhambra-jorge-lee",
            "description": "Inspirado en Tom Ford Lost Cherry. Cereza, licor de cereza y almendra amarga; cereza �cida, rosa turca y jazm�n; vainilla, haba tonka, canela, b�lsamo de Per�, s�ndalo, vetiver y cedro.",
            "short_description": "Inspirado en Lost Cherry: cereza, almendra, vainilla, tonka",
            "gender": "UNISEX",
            "olfactory_family": "Floral Fruity Gourmand",
            "concentration": "EDP",
            "top_notes": "Cereza, Licor de cereza, Almendra amarga",
            "heart_notes": "Cereza �cida, Rosa turca, Jazm�n sambac",
            "base_notes": "Vainilla, Haba tonka, Canela, B�lsamo de Per�, S�ndalo, Vetiver, Cedro",
            "is_featured": False,
            "is_new_arrival": True,
            "variants": [
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 139900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 40,
                    "is_default": True,
                },
                {
                    "name": "Decant 10 ml",
                    "size_ml": 10,
                    "price_mxn": 27900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 75,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/alhambra-jorge-lee-1.jpg",
                    "alt_text": "Maison Alhambra Jorge Lee frasco rojo",
                    "is_primary": True,
                },
            ],
        },
        # DIOR
        {
            "brand_slug": "dior",
            "category_slug": "clasicos-atemporales",
            "name": "Dior Sauvage",
            "slug": "dior-sauvage",
            "description": "La ic�nica fragancia masculina fresca y amaderada. Bergamota de Calabria, pimienta de Sichuan, lavanda, vetiver de Hait�, ambroxan y cedro.",
            "short_description": "Fresca amaderada: bergamota, pimienta, ambroxan, cedro",
            "gender": "MEN",
            "olfactory_family": "Aromatic Foug�re",
            "concentration": "EDP",
            "top_notes": "Bergamota de Calabria, Pimienta de Sichuan",
            "heart_notes": "Lavanda, Pimienta rosa, Vetiver, Geranio, Pachul�",
            "base_notes": "Ambroxan, Cedro, Labdanum",
            "is_featured": True,
            "is_new_arrival": False,
            "variants": [
                {
                    "name": "60 ml",
                    "size_ml": 60,
                    "price_mxn": 289900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 25,
                    "is_default": True,
                },
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 389900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 18,
                    "is_default": False,
                },
                {
                    "name": "200 ml",
                    "size_ml": 200,
                    "price_mxn": 549900,
                    "inventory_source": InventorySource.SUPPLIER_STOCK,
                    "stock_on_hand": 8,
                    "lead_time_days": 7,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/dior-sauvage-1.jpg",
                    "alt_text": "Dior Sauvage frasco azul degradado",
                    "is_primary": True,
                },
            ],
        },
        {
            "brand_slug": "dior",
            "category_slug": "clasicos-atemporales",
            "name": "Dior J'adore",
            "slug": "dior-jadore",
            "description": "Emblem�tica fragancia floral femenina. Ylang-ylang, rosa damascena, jazm�n sambac, nardos y melocot�n.",
            "short_description": "Floral ic�nico: ylang-ylang, rosa, jazm�n, nardos",
            "gender": "WOMEN",
            "olfactory_family": "Floral Fruity",
            "concentration": "EDP",
            "top_notes": "Ylang-ylang, Melocot�n, Pera, Bergamota, Mandarina",
            "heart_notes": "Rosa damascena, Jazm�n sambac, Nardos, Orqu�dea, Ciruela",
            "base_notes": "Vainilla, Almizcle, Cedro, S�ndalo, Grosella negra",
            "is_featured": True,
            "is_new_arrival": False,
            "variants": [
                {
                    "name": "50 ml",
                    "size_ml": 50,
                    "price_mxn": 279900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 22,
                    "is_default": True,
                },
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 379900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 15,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/dior-jadore-1.jpg",
                    "alt_text": "Dior J'adore frasco �nfora dorado",
                    "is_primary": True,
                },
            ],
        },
        # VERSACE
        {
            "brand_slug": "versace",
            "category_slug": "clasicos-atemporales",
            "name": "Versace Eros",
            "slug": "versace-eros",
            "description": "Fragancia masculina apasionada y sensual. Menta, manzana verde, lim�n; haba tonka, geranio, ambroxan; vainilla, vetiver, musgo de roble, cedro.",
            "short_description": "Arom�tica foug�re: menta, manzana, haba tonka, ambroxan",
            "gender": "MEN",
            "olfactory_family": "Aromatic Foug�re",
            "concentration": "EDT",
            "top_notes": "Menta, Manzana verde, Lim�n",
            "heart_notes": "Haba tonka, Geranio, Ambroxan",
            "base_notes": "Vainilla, Vetiver, Musgo de roble, Cedro",
            "is_featured": True,
            "is_new_arrival": False,
            "variants": [
                {
                    "name": "50 ml",
                    "size_ml": 50,
                    "price_mxn": 199900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 35,
                    "is_default": True,
                },
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 269900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 28,
                    "is_default": False,
                },
                {
                    "name": "200 ml",
                    "size_ml": 200,
                    "price_mxn": 379900,
                    "inventory_source": InventorySource.SUPPLIER_STOCK,
                    "stock_on_hand": 10,
                    "lead_time_days": 10,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/versace-eros-1.jpg",
                    "alt_text": "Versace Eros frasco turquesa con medusa",
                    "is_primary": True,
                },
            ],
        },
        # CHANEL
        {
            "brand_slug": "chanel",
            "category_slug": "clasicos-atemporales",
            "name": "Chanel Bleu de Chanel",
            "slug": "chanel-bleu-de-chanel",
            "description": "Elegante y atemporal. Lim�n, menta, pimienta rosa, pomelo; jengibre, nuez moscada, jazm�n; incienso, vetiver, cedro, s�ndalo, pachul�, labdanum.",
            "short_description": "Arom�tica amaderada: lim�n, menta, jengibre, incienso, cedro",
            "gender": "MEN",
            "olfactory_family": "Woody Aromatic",
            "concentration": "EDP",
            "top_notes": "Lim�n, Menta, Pimienta rosa, Pomelo",
            "heart_notes": "Jengibre, Nuez moscada, Jazm�n, Mel�n",
            "base_notes": "Incienso, Vetiver, Cedro, S�ndalo, Pachul�, Labdanum, Almizcle blanco",
            "is_featured": True,
            "is_new_arrival": False,
            "variants": [
                {
                    "name": "50 ml",
                    "size_ml": 50,
                    "price_mxn": 329900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 20,
                    "is_default": True,
                },
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 449900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 12,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/chanel-bleu-1.jpg",
                    "alt_text": "Chanel Bleu de Chanel frasco azul rect�ngular",
                    "is_primary": True,
                },
            ],
        },
        # GIORGIO ARMANI
        {
            "brand_slug": "giorgio-armani",
            "category_slug": "clasicos-atemporales",
            "name": "Giorgio Armani Acqua di Gi�",
            "slug": "giorgio-armani-acqua-di-gio",
            "description": "El cl�sico acu�tico marino. Notas marinas, bergamota, lima, mandarina; jazm�n, romero, ciclamen, melocot�n; almizcle blanco, cedro, pachul�, �mbar.",
            "short_description": "Acu�tico marino: notas marinas, bergamota, jazm�n, almizcle",
            "gender": "MEN",
            "olfactory_family": "Aquatic Aromatic",
            "concentration": "EDT",
            "top_notes": "Notas marinas, Bergamota, Lima, Mandarina, Naranja",
            "heart_notes": "Jazm�n, Romero, Ciclamen, Melocot�n, Fresia, Higuera",
            "base_notes": "Almizcle blanco, Cedro, Pachul�, �mbar, Musgo de roble",
            "is_featured": False,
            "is_new_arrival": False,
            "variants": [
                {
                    "name": "50 ml",
                    "size_ml": 50,
                    "price_mxn": 219900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 30,
                    "is_default": True,
                },
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 299900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 22,
                    "is_default": False,
                },
                {
                    "name": "200 ml",
                    "size_ml": 200,
                    "price_mxn": 429900,
                    "inventory_source": InventorySource.SUPPLIER_STOCK,
                    "stock_on_hand": 8,
                    "lead_time_days": 14,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/armani-acqua-1.jpg",
                    "alt_text": "Armani Acqua di Gi� frasco azul transparente",
                    "is_primary": True,
                },
            ],
        },
        # YSL
        {
            "brand_slug": "ysl",
            "category_slug": "clasicos-atemporales",
            "name": "YSL Y Eau de Parfum",
            "slug": "ysl-y-edp",
            "description": "Moderno y audaz. Bergamota, jengibre, manzana; salvia, enebro, geranio; vetiver, cedro, haba tonka, �mbar gris, ol�bano.",
            "short_description": "Arom�tica foug�re: bergamota, jengibre, salvia, vetiver, tonka",
            "gender": "MEN",
            "olfactory_family": "Aromatic Foug�re",
            "concentration": "EDP",
            "top_notes": "Bergamota, Jengibre, Manzana",
            "heart_notes": "Salvia, Enebro, Geranio",
            "base_notes": "Vetiver, Cedro, Haba tonka, �mbar gris, Ol�bano",
            "is_featured": True,
            "is_new_arrival": True,
            "variants": [
                {
                    "name": "60 ml",
                    "size_ml": 60,
                    "price_mxn": 269900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 25,
                    "is_default": True,
                },
                {
                    "name": "100 ml",
                    "size_ml": 100,
                    "price_mxn": 359900,
                    "inventory_source": InventorySource.OWN_STOCK,
                    "stock_on_hand": 18,
                    "is_default": False,
                },
            ],
            "images": [
                {
                    "url": "https://example.com/images/ysl-y-1.jpg",
                    "alt_text": "YSL Y EDP frasco azul oscuro met�lico",
                    "is_primary": True,
                },
            ],
        },
    ]

    products_map = {}
    for pdata in products_data:
        brand = brands[pdata["brand_slug"]]
        category = categories.get(pdata["category_slug"])

        product = db.query(Product).filter(Product.slug == pdata["slug"]).first()
        if not product:
            product = Product(
                name=pdata["name"],
                slug=pdata["slug"],
                description=pdata["description"],
                short_description=pdata["short_description"],
                brand_id=brand.id,
                category_id=category.id if category else None,
                gender=pdata["gender"],
                olfactory_family=pdata["olfactory_family"],
                concentration=pdata["concentration"],
                top_notes=pdata["top_notes"],
                heart_notes=pdata["heart_notes"],
                base_notes=pdata["base_notes"],
                is_active=True,
                is_featured=pdata["is_featured"],
                is_new_arrival=pdata["is_new_arrival"],
                created_at=now,
                updated_at=now,
            )
            db.add(product)
            db.flush()

            # Create variants
            for _i, vdata in enumerate(pdata["variants"]):
                sku = f"{brand.slug.upper()[:4]}-{product.slug.upper().replace('-', '')[:8]}-{vdata['size_ml']}ML"
                variant = ProductVariant(
                    product_id=product.id,
                    sku=sku,
                    name=vdata["name"],
                    size_ml=vdata["size_ml"],
                    price_mxn=vdata["price_mxn"],
                    compare_at_price_mxn=vdata.get("compare_at_price_mxn"),
                    inventory_source=vdata["inventory_source"],
                    stock_on_hand=vdata["stock_on_hand"],
                    lead_time_days=vdata.get("lead_time_days"),
                    is_active=True,
                    is_default=vdata.get("is_default", False),
                    created_at=now,
                    updated_at=now,
                )
                db.add(variant)
                db.flush()

                # Create inventory record
                inventory = Inventory(
                    variant_id=variant.id,
                    stock_on_hand=vdata["stock_on_hand"],
                    reserved_quantity=0,
                    available_quantity=vdata["stock_on_hand"],
                    reorder_point=10,
                    reorder_quantity=50,
                    is_tracked=True,
                    allow_backorder=vdata["inventory_source"] != InventorySource.OWN_STOCK,
                    created_at=now,
                    updated_at=now,
                    last_counted_at=now,
                )
                db.add(inventory)

            # Create images
            for i, img_data in enumerate(pdata["images"]):
                image = ProductImage(
                    product_id=product.id,
                    url=img_data["url"],
                    alt_text=img_data["alt_text"],
                    display_order=i,
                    is_primary=img_data["is_primary"],
                    created_at=now,
                )
                db.add(image)

        products_map[pdata["slug"]] = product

    db.commit()
    return products_map


def main():
    """Main seed function."""
    print("Starting catalog seed...")

    SessionLocal = get_session_local("sqlite:///./alembic_dev.db")
    db = SessionLocal()

    try:
        print("Seeding brands...")
        brands = seed_brands(db)
        print(f"  Created/found {len(brands)} brands")
        count = db.query(Brand).count()
        print(f"  DB now has {count} brands")

        print("Seeding categories...")
        categories = seed_categories(db)
        print(f"  Created/found {len(categories)} categories")
        count = db.query(Category).count()
        print(f"  DB now has {count} categories")

        print("Seeding products with variants, images, and inventory...")
        products = seed_products(db, brands, categories)
        print(f"  Created/found {len(products)} products")
        count = db.query(Product).count()
        print(f"  DB now has {count} products")

        print("\n[OK] Catalog seed completed successfully!")
        print(f"   Brands: {len(brands)}")
        print(f"   Categories: {len(categories)}")
        print(f"   Products: {len(products)}")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Error during seed: {e}")
        import traceback

        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
