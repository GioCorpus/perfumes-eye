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

// Local product images by slug - served from frontend/public/images/perfumes-100ml/
// All images are SVG format with 100ml bottle visuals and "100 ml" label
const PRODUCT_IMAGES: Record<string, string> = {
  // === CURRENT 11 PRODUCTS IN DATABASE ===
  // Designer (5)
  'chanel-no-5': '/images/perfumes-100ml/chanel-no-5-100ml.svg',
  'dior-sauvage': '/images/perfumes-100ml/dior-sauvage-100ml.svg',
  'armani-acqua-di-gio': '/images/perfumes-100ml/armani-acqua-di-gio-100ml.svg',
  'versace-bright-crystal': '/images/perfumes-100ml/versace-bright-crystal-100ml.svg',
  'carolina-herrera-good-girl': '/images/perfumes-100ml/carolina-herrera-good-girl-100ml.svg',
  
  // Arabian (6)
  'lattafa-khamrah': '/images/perfumes-100ml/lattafa-khamrah-100ml.svg',
  'afnan-supremacy-not-only-intense': '/images/perfumes-100ml/afnan-supremacy-not-only-intense-100ml.svg',
  'armaf-club-nuit-intense-man': '/images/perfumes-100ml/armaf-club-nuit-intense-man-100ml.svg',
  'rasasi-hawas-for-him': '/images/perfumes-100ml/rasasi-hawas-for-him-100ml.svg',
  'al-haramain-amber-oud-gold-edition': '/images/perfumes-100ml/al-haramain-amber-oud-gold-edition-100ml.svg',
  'maison-alhambra-kismet-angel': '/images/perfumes-100ml/maison-alhambra-kismet-angel-100ml.svg',
  
  // === LEGACY / FUTURE PRODUCTS (kept for reference - will fallback to default) ===
  'versace-eros-flame': '/images/perfumes-100ml/default-bottle-100ml.svg',
  'chanel-bleu-de-chanel': '/images/perfumes-100ml/default-bottle-100ml.svg',
  'giorgio-armani-acqua-di-gio-parfum': '/images/perfumes-100ml/default-bottle-100ml.svg',
  'ysl-y-eau-de-parfum': '/images/perfumes-100ml/default-bottle-100ml.svg',
};

export function useProducts(pageSize = 50) {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchProducts = useCallback(async () => {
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

    const loadProducts = async () => {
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

    loadProducts();

    return () => {
      cancelled = true;
    };
  }, [pageSize]);

  const retry = useCallback(() => {
    fetchProducts();
  }, [fetchProducts]);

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

  return {
    name: product.name,
    brand: product.brand_name,
    price: variant?.price_mxn ? variant.price_mxn / 100 : product.min_price_mxn / 100,
    originalPrice: variant?.compare_at_price_mxn && variant.compare_at_price_mxn > 0
      ? variant.compare_at_price_mxn / 100
      : undefined,
    image: finalImage,
    inventoryType: variant?.inventory_source === 'OWN_STOCK'
      ? 'own_stock'
      : variant?.inventory_source === 'SUPPLIER_STOCK'
        ? 'supplier_stock'
        : 'made_to_order' as const,
    onClick: () => {},
    onAddToCart: () => {},
    onFavoriteToggle: () => {},
  };
}