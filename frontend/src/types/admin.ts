/** Tipos para el Dashboard Administrativo */

// ==================== API Response Types ====================

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ProductItem {
  id: number;
  name: string;
  slug: string;
  brand_name: string;
  brand_origin_type: 'ARABIAN' | 'DESIGNER';
  gender: 'MEN' | 'WOMEN' | 'UNISEX';
  is_featured: boolean;
  is_new_arrival: boolean;
  is_active: boolean;
  min_price_mxn: number;      // centavos MXN
  max_price_mxn: number;      // centavos MXN
  default_variant: {
    sku: string;
    stock_on_hand: number;
    inventory_source: 'OWN_STOCK' | 'SUPPLIER_STOCK';
  };
  primary_image_url: string | null;
}

export interface BrandItem {
  id: number;
  name: string;
  slug: string;
  origin_type: 'ARABIAN' | 'DESIGNER';
  is_active: boolean;
}

export interface HealthStatus {
  status: string;
  application: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

// ==================== Dashboard Computed Types ====================

export interface DashboardKPIs {
  totalProducts: number;
  totalBrands: number;
  featuredCount: number;
  newArrivalCount: number;
  avgPrice: number;           // centavos MXN
  maxPrice: number;           // centavos MXN
  minPrice: number;           // centavos MXN
  totalStock: number;
  dbStatus: 'ok' | 'error';
}

export interface PriceBarData {
  name: string;
  price: number;              // centavos MXN
}

export interface GenderDistribution {
  gender: 'MEN' | 'WOMEN' | 'UNISEX';
  count: number;
  color: string;
}

export interface StockAlertItem {
  productName: string;
  brandName: string;
  variantName: string;
  stock: number;
  isLow: boolean;
}

export interface DashboardData {
  kpis: DashboardKPIs;
  products: ProductItem[];
  brands: BrandItem[];
  priceBars: PriceBarData[];
  genderDistribution: GenderDistribution[];
  stockAlerts: StockAlertItem[];
}

// ==================== Hook Types ====================

export interface UseDashboardReturn {
  data: DashboardData | null;
  loading: boolean;
  error: string | null;
  refresh: () => Promise<void>;
}