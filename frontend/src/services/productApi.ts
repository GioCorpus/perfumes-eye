import api from './api';

// --- Types matching backend ProductDetail schema ---

export interface ProductImage {
  id: number;
  product_id: number;
  url: string;
  alt_text: string | null;
  display_order: number;
  is_primary: boolean;
  created_at: string;
}

export interface ProductVariant {
  id: number;
  product_id: number;
  sku: string;
  name: string;
  size_ml: number | null;
  is_tester: boolean;
  price_mxn: number;
  compare_at_price_mxn: number | null;
  inventory_source: 'OWN_STOCK' | 'SUPPLIER_STOCK' | 'MADE_TO_ORDER';
  stock_on_hand: number;
  lead_time_days: number | null;
  is_active: boolean;
  is_default: boolean;
  created_at: string;
  updated_at: string;
}

export interface Product {
  id: number;
  name: string;
  slug: string;
  short_description: string | null;
  brand_id: number;
  brand_name: string;
  brand_slug: string;
  brand_origin_type: 'ARABIAN' | 'DESIGNER';
  category_id: number | null;
  category_name: string | null;
  category_slug: string | null;
  gender: 'MEN' | 'WOMEN' | 'UNISEX';
  olfactory_family: string | null;
  concentration: string | null;
  is_active: boolean;
  is_featured: boolean;
  is_new_arrival: boolean;
  created_at: string;
  updated_at: string;
  min_price_mxn: number;
  max_price_mxn: number;
  has_discount: boolean;
  default_variant: ProductVariant | null;
  primary_image_url: string | null;
  description: string | null;
  top_notes: string | null;
  heart_notes: string | null;
  base_notes: string | null;
  meta_title: string | null;
  meta_description: string | null;
  variants: ProductVariant[];
  images: ProductImage[];
}

export interface ProductListResponse {
  items: Product[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ProductFilterParams {
  q?: string;
  origin_type?: 'ARABIAN' | 'DESIGNER';
  brand?: string;
  category?: string;
  gender?: 'MEN' | 'WOMEN' | 'UNISEX';
  olfactory_family?: string;
  inventory_source?: 'OWN_STOCK' | 'SUPPLIER_STOCK' | 'MADE_TO_ORDER';
  min_price?: number;
  max_price?: number;
  is_featured?: boolean;
  is_new_arrival?: boolean;
}

export type ProductSort = 'featured' | 'price_asc' | 'price_desc' | 'newest' | 'name_asc' | 'name_desc';

// --- API Functions ---

export async function fetchProducts(
  page = 1,
  pageSize = 20,
  filters: ProductFilterParams = {},
  sort: ProductSort = 'featured'
): Promise<ProductListResponse> {
  const params = new URLSearchParams();
  params.set('page', page.toString());
  params.set('page_size', pageSize.toString());
  params.set('sort', sort);

  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      params.set(key, value.toString());
    }
  });

  const response = await api.get<ProductListResponse>(`/products?${params.toString()}`);
  return response.data;
}

export async function fetchProduct(slug: string): Promise<Product> {
  const response = await api.get<Product>(`/products/${slug}`);
  return response.data;
}

export async function fetchFeaturedProducts(limit = 8): Promise<Product[]> {
  const response = await api.get<Product[]>(`/products/featured?limit=${limit}`);
  return response.data;
}

export async function fetchNewArrivals(limit = 8): Promise<Product[]> {
  const response = await api.get<Product[]>(`/products/new-arrivals?limit=${limit}`);
  return response.data;
}

export async function fetchProductsByGender(gender: 'MEN' | 'WOMEN' | 'UNISEX', limit = 8): Promise<Product[]> {
  const response = await api.get<Product[]>(`/products/gender/${gender}?limit=${limit}`);
  return response.data;
}

export async function fetchRelatedProducts(slug: string, limit = 4): Promise<Product[]> {
  const response = await api.get<Product[]>(`/products/${slug}/related?limit=${limit}`);
  return response.data;
}

// --- Helpers ---

export function formatMXN(cents: number): string {
  return new Intl.NumberFormat('es-MX', {
    style: 'currency',
    currency: 'MXN',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(cents / 100);
}

export function getInventoryLabel(source: 'OWN_STOCK' | 'SUPPLIER_STOCK' | 'MADE_TO_ORDER'): { label: string; variant: 'success' | 'champagne' | 'outline' } {
  switch (source) {
    case 'OWN_STOCK':
      return { label: 'En existencia · Envío inmediato', variant: 'success' };
    case 'SUPPLIER_STOCK':
      return { label: 'Bajo pedido · 3-5 días hábiles', variant: 'champagne' };
    case 'MADE_TO_ORDER':
      return { label: 'Hecho a pedido · 7-14 días hábiles', variant: 'outline' };
    default:
      return { label: 'Consultar disponibilidad', variant: 'outline' };
  }
}

export function getGenderLabel(gender: 'MEN' | 'WOMEN' | 'UNISEX'): string {
  switch (gender) {
    case 'MEN':
      return 'Hombre';
    case 'WOMEN':
      return 'Mujer';
    case 'UNISEX':
      return 'Unisex';
    default:
      return gender;
  }
}

export function getOriginTypeLabel(origin: 'ARABIAN' | 'DESIGNER'): { label: string; color: string } {
  if (origin === 'ARABIAN') {
    return { label: 'Perfumería Árabe', color: 'text-purple-600 bg-purple-50' };
  }
  return { label: 'Perfumería de Diseñador', color: 'text-amber-700 bg-amber-50' };
}