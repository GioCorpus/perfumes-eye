import { useState, useEffect, useCallback } from 'react';

export interface Product {
  id: number;
  name: string;
  slug: string;
  short_description: string | null;
  brand_name: string;
  brand_slug: string;
  brand_origin_type: 'ARABIAN' | 'DESIGNER';
  gender: 'MEN' | 'WOMEN' | 'UNISEX';
  olfactory_family: string | null;
  concentration: string | null;
  is_featured: boolean;
  is_new_arrival: boolean;
  is_active: boolean;
  min_price_mxn: number;
  max_price_mxn: number;
  default_variant: {
    sku: string;
    stock_on_hand: number;
    inventory_source: 'OWN_STOCK' | 'SUPPLIER_STOCK' | 'MADE_TO_ORDER';
    price_mxn: number;
    compare_at_price_mxn: number | null;
  } | null;
  primary_image_url: string | null;
}

export interface ProductsResponse {
  items: Product[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

const API_BASE = "/api/v1";
const FETCH_TIMEOUT = 8000; // 8 seconds

// Local product images from public/images/perfumes-100ml/
// All 16 products now have local images (SVG or JPG)
const PRODUCT_IMAGES: Record<string, string> = {
  // Arabian fragrances
  'lattafa-asad': '/images/perfumes-100ml/lattafa-asad-100ml.jpg',
  'lattafa-khamrah': '/images/perfumes-100ml/lattafa-khamrah-100ml.svg',
  'afnan-supremacy-not-only-intense': '/images/perfumes-100ml/afnan-supremacy-not-only-intense-100ml.svg',
  'armaf-club-nuit-intense-man': '/images/perfumes-100ml/armaf-club-nuit-intense-man-100ml.svg',
  'rasasi-hawas-for-him': '/images/perfumes-100ml/rasasi-hawas-for-him-100ml.svg',
  'al-haramain-amber-oud-gold-edition': '/images/perfumes-100ml/al-haramain-amber-oud-gold-edition-100ml.svg',
  'maison-alhambra-kismet-angel': '/images/perfumes-100ml/maison-alhambra-kismet-angel-100ml.svg',
  
  // Designer fragrances
  'chanel-no-5': '/images/perfumes-100ml/chanel-no-5-100ml.svg',
  'dior-sauvage': '/images/perfumes-100ml/dior-sauvage-100ml.svg',
  'armani-acqua-di-gio': '/images/perfumes-100ml/armani-acqua-di-gio-100ml.svg',
  'versace-bright-crystal': '/images/perfumes-100ml/versace-bright-crystal-100ml.svg',
  'carolina-herrera-good-girl': '/images/perfumes-100ml/carolina-herrera-good-girl-100ml.svg',
  'creed-aventus': '/images/perfumes-100ml/creed-aventus-100ml.jpg',
  'tom-ford-oud-wood': '/images/perfumes-100ml/tom-ford-oud-wood-100ml.jpg',
  'ysl-y-edp': '/images/perfumes-100ml/ysl-y-edp-100ml.jpg',
  'bleu-de-chanel-edp': '/images/perfumes-100ml/bleu-de-chanel-edp-100ml.jpg',
};

export function useProducts(pageSize = 50) {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadProducts = useCallback(async () => {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), FETCH_TIMEOUT);

    try {
      setLoading(true);
      setError(null);

      const response = await fetch(
        `${API_BASE}/products?page_size=${pageSize}`,
        { signal: controller.signal }
      );

      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data: ProductsResponse = await response.json();
      setProducts(data.items);
    } catch (err) {
      clearTimeout(timeoutId);
      if (err instanceof Error) {
        if (err.name === 'AbortError') {
          setError('El servidor tardó demasiado en responder. Verifica que el backend esté corriendo.');
        } else if (err.message.includes('Failed to fetch') || err.message.includes('NetworkError')) {
          setError('No se pudo conectar al servidor. Verifica que el backend esté corriendo.');
        } else {
          setError(err.message);
        }
      } else {
        setError('Error desconocido al cargar productos');
      }
    } finally {
      setLoading(false);
    }
  }, [pageSize]);

  useEffect(() => {
    let cancelled = false;

    const fetchData = async () => {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), FETCH_TIMEOUT);

      try {
        setLoading(true);
        setError(null);

        const response = await fetch(
          `${API_BASE}/products?page_size=${pageSize}`,
          { signal: controller.signal }
        );

        clearTimeout(timeoutId);

        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const data: ProductsResponse = await response.json();

        if (!cancelled) {
          setProducts(data.items);
        }
      } catch (err) {
        clearTimeout(timeoutId);
        if (!cancelled) {
          if (err instanceof Error) {
            if (err.name === 'AbortError') {
              setError('El servidor tardó demasiado en responder. Verifica que el backend esté corriendo.');
            } else if (err.message.includes('Failed to fetch') || err.message.includes('NetworkError')) {
              setError('No se pudo conectar al servidor. Verifica que el backend esté corriendo.');
            } else {
              setError(err.message);
            }
          } else {
            setError('Error desconocido al cargar productos');
          }
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    fetchData();

    return () => {
      cancelled = true;
    };
  }, [pageSize]);

  const retry = useCallback(() => {
    loadProducts();
  }, [loadProducts]);

  return { products, loading, error, retry };
}

// Helper to transform API product to FragranceCard format
export function mapProductToCard(product: Product) {
  const variant = product.default_variant;

  // Prioritize mapped image, filter out example.com placeholder URLs
  const mappedImage = PRODUCT_IMAGES[product.slug];
  const apiImage = product.primary_image_url?.includes('example.com')
    ? undefined
    : product.primary_image_url ?? undefined;
  const finalImage = mappedImage ?? apiImage;

  let inventoryType: 'own_stock' | 'supplier_stock' | 'made_to_order' = 'own_stock';
  if (variant?.inventory_source === 'OWN_STOCK') {
    inventoryType = 'own_stock';
  } else if (variant?.inventory_source === 'SUPPLIER_STOCK') {
    inventoryType = 'supplier_stock';
  } else {
    inventoryType = 'made_to_order';
  }

  return {
    name: product.name,
    brand: product.brand_name,
    price: variant?.price_mxn ? variant.price_mxn / 100 : product.min_price_mxn / 100,
    originalPrice: variant?.compare_at_price_mxn && variant.compare_at_price_mxn > 0
      ? variant.compare_at_price_mxn / 100
      : undefined,
    image: finalImage,
    inventoryType,
    onClick: () => {},
    onAddToCart: () => {},
    onFavoriteToggle: () => {},
  };
}