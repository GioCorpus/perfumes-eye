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

// Real product images by slug (replacing example.com placeholder URLs)
// Using Unsplash for reliable CORS-free images - all 100ml product shots
const PRODUCT_IMAGES: Record<string, string> = {
  // === CURRENT 11 PRODUCTS IN DATABASE ===
  // Designer (5)
  'chanel-no-5':
    'https://images.unsplash.com/photo-1541643600914-78b084683702?w=400&q=80',
  'dior-sauvage':
    'https://images.unsplash.com/photo-1547887537-6158d64c35b3?w=400&q=80',
  'armani-acqua-di-gio':
    'https://images.unsplash.com/photo-1619994403073-2cec844b8e63?w=400&q=80',
  'versace-bright-crystal':
    'https://images.unsplash.com/photo-1587017539504-67cfbddac569?w=400&q=80',
  'carolina-herrera-good-girl':
    'https://images.unsplash.com/photo-1592945403407-9caf930b4f2b?w=400&q=80',
  
  // Arabian (6)
  'lattafa-khamrah':
    'https://images.unsplash.com/photo-1594035910387-fea47794261f?w=400&q=80',
  'afnan-supremacy-not-only-intense':
    'https://images.unsplash.com/photo-1595425971523-619691a173b7?w=400&q=80',
  'armaf-club-nuit-intense-man':
    'https://images.unsplash.com/photo-1592945403407-9caf930b4f2b?w=400&q=80',
  'rasasi-hawas-for-him':
    'https://images.unsplash.com/photo-1547887537-6158d64c35b3?w=400&q=80',
  'al-haramain-amber-oud-gold-edition':
    'https://images.unsplash.com/photo-1585386959984-a4155224a1ad?w=400&q=80',
  'maison-alhambra-kismet-angel':
    'https://images.unsplash.com/photo-1594035910387-fea47794261f?w=400&q=80',
  
  // === LEGACY / FUTURE PRODUCTS (kept for reference) ===
  'versace-eros-flame':
    'https://images.unsplash.com/photo-1547887537-6158d64c35b3?w=400&q=80',
  'chanel-bleu-de-chanel':
    'https://images.unsplash.com/photo-1541643600914-78b084683702?w=400&q=80',
  'giorgio-armani-acqua-di-gio-parfum':
    'https://images.unsplash.com/photo-1619994403073-2cec844b8e63?w=400&q=80',
  'ysl-y-eau-de-parfum':
    'https://images.unsplash.com/photo-1595425971523-619691a173b7?w=400&q=80',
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