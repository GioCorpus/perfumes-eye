import { useState, useEffect } from 'react';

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

export function useProducts(pageSize = 50) {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchProducts() {
      setLoading(true);
      setError(null);

      try {
        const response = await fetch(
          `http://127.0.0.1:8000/api/v1/products?page_size=${pageSize}`
        );

        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const data: ProductsResponse = await response.json();

        if (!cancelled) {
          setProducts(data.items);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : 'Error desconocido');
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    fetchProducts();

    return () => {
      cancelled = true;
    };
  }, [pageSize]);

  return { products, loading, error };
}

// Helper to transform API product to FragranceCard format
export function mapProductToCard(product: Product) {
  const variant = product.default_variant;

  return {
    name: product.name,
    brand: product.brand_name,
    price: variant?.price_mxn ? variant.price_mxn / 100 : product.min_price_mxn / 100,
    originalPrice: variant?.compare_at_price_mxn && variant.compare_at_price_mxn > 0
      ? variant.compare_at_price_mxn / 100
      : undefined,
    image: product.primary_image_url && !product.primary_image_url.includes('example.com')
      ? product.primary_image_url
      : undefined,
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