"""
Seed script para poblar el catálogo inicial de Perfumes EYE.
Ejecutar desde la carpeta backend con el venv activado:
  python scripts/seed_catalog.py

16 productos: 7 árabes + 9 de diseñador, precios en MXN (centavos), stock=5 cada variante
"""

from __future__ import annotations

import os
import sys
from datetime import UTC, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session

from app.db.session import get_engine
from app.models.brand import Brand
from app.models.category import Category
from app.models.product import InventorySource, Product, ProductVariant


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.%f")


def get_or_create(session, model, filters: dict, defaults: dict):
    obj = session.query(model).filter_by(**filters).first()
    if obj:
        print(f"  [EXISTS] Ya existe: {model.__name__} {filters}")
        return obj, False
    obj = model(**{**filters, **defaults})
    session.add(obj)
    session.flush()
    print(f"  [CREATED] Creado: {model.__name__} {filters}")
    return obj, True


BRANDS = [
    {
        "name": "Lattafa",
        "slug": "lattafa",
        "origin_type": "ARABIAN",
        "description": "Marca árabe de perfumería de lujo accesible, reconocida por su excelente proyección y longevidad.",
    },
    {
        "name": "Afnan",
        "slug": "afnan",
        "origin_type": "ARABIAN",
        "description": "Casa árabe de fragancias premium con inspiración en la tradición perfumista de Oriente Medio.",
    },
    {
        "name": "Armaf",
        "slug": "armaf",
        "origin_type": "ARABIAN",
        "description": "Marca árabe que ofrece alternativas de alta calidad a fragancias de diseñador famosas.",
    },
    {
        "name": "Rasasi",
        "slug": "rasasi",
        "origin_type": "ARABIAN",
        "description": "Casa perfumista de Dubái con más de 40 años de tradición en perfumería árabe.",
    },
    {
        "name": "Al Haramain",
        "slug": "al-haramain",
        "origin_type": "ARABIAN",
        "description": "Legendaria casa árabe fundada en 1970, pionera en la perfumería de Oriente Medio.",
    },
    {
        "name": "Maison Alhambra",
        "slug": "maison-alhambra",
        "origin_type": "ARABIAN",
        "description": "Marca árabe moderna que reinterpretar clásicos de la perfumería de lujo.",
    },
    {
        "name": "Chanel",
        "slug": "chanel",
        "origin_type": "DESIGNER",
        "description": "Maison de moda y perfumería francesa fundada en 1910.",
    },
    {
        "name": "Dior",
        "slug": "dior",
        "origin_type": "DESIGNER",
        "description": "Casa de alta costura francesa con una icónica línea de fragancias.",
    },
    {
        "name": "Giorgio Armani",
        "slug": "armani",
        "origin_type": "DESIGNER",
        "description": "Marca italiana de lujo reconocida por sus perfumes elegantes.",
    },
    {
        "name": "Versace",
        "slug": "versace",
        "origin_type": "DESIGNER",
        "description": "Icónica casa italiana conocida por su estilo audaz y fragancias intensas.",
    },
    {
        "name": "Carolina Herrera",
        "slug": "carolina-herrera",
        "origin_type": "DESIGNER",
        "description": "Firma venezolana-estadounidense de moda y perfumería.",
    },
    # New brands for additional showcase fragrances
    {
        "name": "Yves Saint Laurent",
        "slug": "ysl",
        "origin_type": "DESIGNER",
        "description": "Casa de moda francesa icónica, sinónimo de audacia y elegancia en perfumería.",
    },
    {
        "name": "Tom Ford",
        "slug": "tom-ford",
        "origin_type": "DESIGNER",
        "description": "Marca de lujo estadounidense que redefinió la perfumería nicho con composiciones audaces.",
    },
    {
        "name": "Creed",
        "slug": "creed",
        "origin_type": "DESIGNER",
        "description": "Casa perfumista británica con más de 260 años de tradición, proveedora de casas reales.",
    },
]

CATEGORIES = [
    {"name": "Mujer", "slug": "mujer", "gender": "WOMEN", "description": "Fragancias femeninas"},
    {"name": "Hombre", "slug": "hombre", "gender": "MEN", "description": "Fragancias masculinas"},
    {"name": "Unisex", "slug": "unisex", "gender": "UNISEX", "description": "Fragancias unisex"},
]


PRODUCTS = [
    {
        "product": {
            "name": "Lattafa Khamrah",
            "slug": "lattafa-khamrah",
            "description": "Una fragancia cálida y especiada con notas de canela, nuez moscada y vainilla. Dulce, acogedora y con excelente proyección.",
            "short_description": "Especiada dulce con canela y vainilla.",
            "gender": "UNISEX",
            "olfactory_family": "Oriental Especiada",
            "concentration": "Eau de Parfum",
            "top_notes": "Canela, Nuez Moscada, Bergamota",
            "heart_notes": "Dátiles, Praliné, Tubérculo",
            "base_notes": "Vainilla, Haba Tonka, Benjuí, Madera de Agar",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": False,
        },
        "brand_slug": "lattafa",
        "category_slug": "unisex",
        "variants": [
            {
                "sku": "LAT-KHA-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 89000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    {
        "product": {
            "name": "Afnan Supremacy Not Only Intense",
            "slug": "afnan-supremacy-not-only-intense",
            "description": "Una fragancia intensa y sofisticada con apertura cítrica y corazón floral-amaderado. Elegante y duradera.",
            "short_description": "Cítrica amaderada intensa y elegante.",
            "gender": "MEN",
            "olfactory_family": "Amaderada Aromática",
            "concentration": "Eau de Parfum",
            "top_notes": "Bergamota, Manzana, Piña, Grosella Negra",
            "heart_notes": "Rosa, Jazmín, Abedul, Pachulí",
            "base_notes": "Almizcle, Roble, Ámbar Gris, Vainilla",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": False,
        },
        "brand_slug": "afnan",
        "category_slug": "hombre",
        "variants": [
            {
                "sku": "AFN-SNO-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 135000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    {
        "product": {
            "name": "Armaf Club de Nuit Intense Man",
            "slug": "armaf-club-nuit-intense-man",
            "description": "La alternativa árabe por excelencia a Creed Aventus. Apertura explosiva de piña y bergamota, fondo ahumado y amaderado.",
            "short_description": "Alternativa a Aventus: piña, abedul, almizcle.",
            "gender": "MEN",
            "olfactory_family": "Frutal Amaderada",
            "concentration": "Eau de Parfum",
            "top_notes": "Limón, Piña, Bergamota, Grosella Negra, Manzana",
            "heart_notes": "Rosa, Jazmín, Abedul",
            "base_notes": "Almizcle, Ámbar Gris, Vainilla, Haba Tonka",
            "is_active": True,
            "is_featured": False,
            "is_new_arrival": False,
        },
        "brand_slug": "armaf",
        "category_slug": "hombre",
        "variants": [
            {
                "sku": "ARM-CNI-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 92000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    {
        "product": {
            "name": "Rasasi Hawas for Him",
            "slug": "rasasi-hawas-for-him",
            "description": "Fragancia acuática masculina con notas de manzana, bergamota y ámbar gris. Fresca, deportiva y muy versátil.",
            "short_description": "Acuática fresca con manzana y ámbar gris.",
            "gender": "MEN",
            "olfactory_family": "Acuática Aromática",
            "concentration": "Eau de Parfum",
            "top_notes": "Manzana, Bergamota, Limón, Canela",
            "heart_notes": "Cardamomo, Nuez Moscada, Lavanda, Agua de Mar",
            "base_notes": "Ámbar Gris, Almizcle, Cedro, Pachulí",
            "is_active": True,
            "is_featured": False,
            "is_new_arrival": True,
        },
        "brand_slug": "rasasi",
        "category_slug": "hombre",
        "variants": [
            {
                "sku": "RAS-HAW-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 118000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    {
        "product": {
            "name": "Al Haramain Amber Oud Gold Edition",
            "slug": "al-haramain-amber-oud-gold-edition",
            "description": "Una joya de la perfumería árabe: ámbar, oud y especias en una composición rica, lujosa y de gran longevidad.",
            "short_description": "Ámbar, oud y especias - lujo árabe puro.",
            "gender": "UNISEX",
            "olfactory_family": "Oriental Amaderada",
            "concentration": "Eau de Parfum",
            "top_notes": "Bergamota, Limón, Verde",
            "heart_notes": "Rosa, Jazmín, Especias, Madera de Agar",
            "base_notes": "Ámbar, Oud, Vainilla, Haba Tonka, Almizcle",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": False,
        },
        "brand_slug": "al-haramain",
        "category_slug": "unisex",
        "variants": [
            {
                "sku": "ALH-AOG-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 142000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    {
        "product": {
            "name": "Maison Alhambra Kismet Angel",
            "slug": "maison-alhambra-kismet-angel",
            "description": "Dulce y celestial: notas de algodón de azúcar, vainilla y frutos rojos. Una fragancia golosa y reconfortante.",
            "short_description": "Golosa dulce con algodón de azúcar y vainilla.",
            "gender": "WOMEN",
            "olfactory_family": "Gourmand",
            "concentration": "Eau de Parfum",
            "top_notes": "Frutos Rojos, Bergamota, Mandarina",
            "heart_notes": "Algodón de Azúcar, Vainilla, Jazmín",
            "base_notes": "Almizcle, Vainilla, Madera de Sándalo, Caramelo",
            "is_active": True,
            "is_featured": False,
            "is_new_arrival": True,
        },
        "brand_slug": "maison-alhambra",
        "category_slug": "mujer",
        "variants": [
            {
                "sku": "MAH-KIS-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 68000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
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
            {
                "sku": "CHAN-N5-50ML",
                "name": "50ml",
                "size_ml": 50,
                "price_mxn": 265000,
                "stock_on_hand": 5,
                "is_default": False,
            },
            {
                "sku": "CHAN-N5-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 350000,
                "stock_on_hand": 5,
                "is_default": True,
            },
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
            {
                "sku": "DIOR-SAU-60ML",
                "name": "60ml",
                "size_ml": 60,
                "price_mxn": 280000,
                "stock_on_hand": 5,
                "is_default": False,
            },
            {
                "sku": "DIOR-SAU-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 380000,
                "stock_on_hand": 5,
                "is_default": True,
            },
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
            {
                "sku": "ARM-ADG-50ML",
                "name": "50ml",
                "size_ml": 50,
                "price_mxn": 190000,
                "stock_on_hand": 5,
                "is_default": False,
            },
            {
                "sku": "ARM-ADG-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 280000,
                "stock_on_hand": 5,
                "is_default": True,
            },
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
            {
                "sku": "VER-BC-50ML",
                "name": "50ml",
                "size_ml": 50,
                "price_mxn": 179000,
                "stock_on_hand": 5,
                "is_default": False,
            },
            {
                "sku": "VER-BC-90ML",
                "name": "90ml",
                "size_ml": 90,
                "price_mxn": 248000,
                "stock_on_hand": 5,
                "is_default": True,
            },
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
            {
                "sku": "CH-GG-50ML",
                "name": "50ml",
                "size_ml": 50,
                "price_mxn": 239000,
                "stock_on_hand": 5,
                "is_default": False,
            },
            {
                "sku": "CH-GG-80ML",
                "name": "80ml",
                "size_ml": 80,
                "price_mxn": 315000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    # ─────────────────────────────────────────────
    # Additional Showcase Fragrances (expand to 16)
    # ─────────────────────────────────────────────
    {
        "product": {
            "name": "Bleu de Chanel Eau de Parfum",
            "slug": "bleu-de-chanel-edp",
            "description": "Una fragancia amaderada aromática que encarna la libertad masculina. Profunda, elegante y atemporal.",
            "short_description": "Amaderada aromática, elegante y libre.",
            "gender": "MEN",
            "olfactory_family": "Amaderada Aromática",
            "concentration": "Eau de Parfum",
            "top_notes": "Limón, Menta, Pimienta Rosa, Pomelo",
            "heart_notes": "Jengibre, Nuez Moscada, Jazmín, Cedro",
            "base_notes": "Sándalo, Pachulí, Incienso, Vetiver, Almizcle Blanco",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": True,
        },
        "brand_slug": "chanel",
        "category_slug": "hombre",
        "variants": [
            {
                "sku": "CHAN-BLEU-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 315000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    {
        "product": {
            "name": "Yves Saint Laurent Y Eau de Parfum",
            "slug": "ysl-y-edp",
            "description": "La esencia de la masculinidad moderna. Fresca, intensa y sensual con notas de salvia, geranio y madera de ámbar.",
            "short_description": "Fresca, intensa y sensual con salvia y ámbar.",
            "gender": "MEN",
            "olfactory_family": "Fougère Aromática",
            "concentration": "Eau de Parfum",
            "top_notes": "Manzana, Jengibre, Bergamota, Aldehídos",
            "heart_notes": "Salvia, Geranio, Bayas de Enebro",
            "base_notes": "Madera de Ámbar, Haba Tonka, Cedro, Vetiver, Olibano",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": True,
        },
        "brand_slug": "ysl",
        "category_slug": "hombre",
        "variants": [
            {
                "sku": "YSL-Y-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 239000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    {
        "product": {
            "name": "Tom Ford Oud Wood",
            "slug": "tom-ford-oud-wood",
            "description": "Una obra maestra de la perfumería nicho. Exótica, ahumada y lujosa con oud, sándalo y vainilla.",
            "short_description": "Exótica, ahumada y lujosa con oud y sándalo.",
            "gender": "UNISEX",
            "olfactory_family": "Oriental Amaderada",
            "concentration": "Eau de Parfum",
            "top_notes": "Pimienta Rosa, Cardamomo, Palo de Rosa",
            "heart_notes": "Madera de Agar (Oud), Sándalo, Vetiver",
            "base_notes": "Haba Tonka, Vainilla, Ámbar",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": True,
        },
        "brand_slug": "tom-ford",
        "category_slug": "unisex",
        "variants": [
            {
                "sku": "TF-OW-50ML",
                "name": "50ml",
                "size_ml": 50,
                "price_mxn": 420000,
                "stock_on_hand": 5,
                "is_default": False,
            },
            {
                "sku": "TF-OW-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 420000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    {
        "product": {
            "name": "Creed Aventus",
            "slug": "creed-aventus",
            "description": "El icono de la perfumería masculina de lujo. Frutal, ahumado y triunfante: piña, abedul y almizcle.",
            "short_description": "Frutal, ahumado y triunfante: piña y abedul.",
            "gender": "MEN",
            "olfactory_family": "Frutal Amaderada",
            "concentration": "Eau de Parfum",
            "top_notes": "Piña, Bergamota, Grosella Negra, Manzana",
            "heart_notes": "Abedul, Pachulí, Jazmín de Marruecos, Rosa",
            "base_notes": "Almizcle, Haba Tonka, Vainilla, Roble, Ámbar Gris",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": True,
        },
        "brand_slug": "creed",
        "category_slug": "hombre",
        "variants": [
            {
                "sku": "CRE-AVE-50ML",
                "name": "50ml",
                "size_ml": 50,
                "price_mxn": 780000,
                "stock_on_hand": 5,
                "is_default": False,
            },
            {
                "sku": "CRE-AVE-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 780000,
                "stock_on_hand": 5,
                "is_default": True,
            },
        ],
    },
    {
        "product": {
            "name": "Lattafa Asad",
            "slug": "lattafa-asad",
            "description": "La joya árabe que rivaliza con Dior Sauvage. Fresca, especiada y con una proyección bestial.",
            "short_description": "Fresca, especiada y con proyección bestial.",
            "gender": "MEN",
            "olfactory_family": "Aromática Especiada",
            "concentration": "Eau de Parfum",
            "top_notes": "Pimienta Negra, Piña, Bergamota",
            "heart_notes": "Lavanda, Geranio, Pachulí",
            "base_notes": "Ámbar, Vainilla, Madera de Agar (Oud), Cedro",
            "is_active": True,
            "is_featured": True,
            "is_new_arrival": True,
        },
        "brand_slug": "lattafa",
        "category_slug": "hombre",
        "variants": [
            {
                "sku": "LAT-ASA-100ML",
                "name": "100ml",
                "size_ml": 100,
                "price_mxn": 68000,
                "stock_on_hand": 5,
                "is_default": True,
            },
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
        brand_map = {}
        for b in BRANDS:
            brand, _ = get_or_create(
                session,
                Brand,
                filters={"slug": b["slug"]},
                defaults={
                    "name": b["name"],
                    "description": b["description"],
                    "origin_type": b["origin_type"],
                    "is_active": True,
                    "created_at": now(),
                    "updated_at": now(),
                },
            )
            brand_map[b["slug"]] = brand
        session.flush()

        print("\n[CATEGORIES] Creando categorias...")
        category_map = {}
        for c in CATEGORIES:
            cat, _ = get_or_create(
                session,
                Category,
                filters={"slug": c["slug"]},
                defaults={
                    "name": c["name"],
                    "gender": c["gender"],
                    "description": c["description"],
                    "is_active": True,
                    "display_order": 0,
                    "created_at": now(),
                    "updated_at": now(),
                },
            )
            category_map[c["slug"]] = cat
        session.flush()

        print("\n[PRODUCTS] Creando productos y variantes...")
        for item in PRODUCTS:
            pd = item["product"]
            brand = brand_map[item["brand_slug"]]
            category = category_map[item["category_slug"]]

            product, created = get_or_create(
                session,
                Product,
                filters={"slug": pd["slug"]},
                defaults={
                    **pd,
                    "brand_id": brand.id,
                    "category_id": category.id,
                    "created_at": now(),
                    "updated_at": now(),
                },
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
                    print(
                        f"     + Variante: {v['sku']} ({v['size_ml']}ml) — ${v['price_mxn'] / 100:.2f} MXN"
                    )

        session.commit()

    print("\n[OK] Seed completado exitosamente.")
    print("   Marcas:     ", len(BRANDS))
    print("   Categorias: ", len(CATEGORIES))
    print("   Productos:  ", len(PRODUCTS))
    print("\nVerifica en: http://127.0.0.1:8000/api/v1/products\n")


if __name__ == "__main__":
    main()
