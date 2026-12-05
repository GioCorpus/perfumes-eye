import { useState, useEffect, useCallback } from 'react';
import { login, getProducts, getBrands, getHealthReady, setAuthToken, getAuthToken } from '../services/adminApi';
import type { DashboardData, DashboardKPIs, ProductItem, BrandItem, PriceBarData, GenderDistribution, StockAlertItem, UseDashboardReturn } from '../types/admin';

// ==================== Helpers de cómputo ====================

function computeKPIs(products: ProductItem[], brands: BrandItem[], dbStatus: 'ok' | 'error'): DashboardKPIs {
  const prices = products.flatMap(p => [p.min_price_mxn, p.max_price_mxn]).filter(p => p > 0);
  const totalStock = products.reduce((sum, p) => sum + p.default_variant.stock_on_hand, 0);
  return {
    totalProducts: products.length,
    totalBrands: brands.length,
    featuredCount: products.filter(p => p.is_featured).length,
    newArrivalCount: products.filter(p => p.is_new_arrival).length,
    avgPrice: prices.length ? Math.round(prices.reduce((a, b) => a + b, 0) / prices.length) : 0,
    maxPrice: prices.length ? Math.max(...prices) : 0,
    minPrice: prices.length ? Math.min(...prices) : 0,
    totalStock,
    dbStatus,
  };
}

function computePriceBars(products: ProductItem[]): PriceBarData[] {
  // Ordenar por precio máximo descendente, tomar top 10
  return [...products]
    .sort((a, b) => b.max_price_mxn - a.max_price_mxn)
    .slice(0, 10)
    .map(p => ({
      name: p.name.split(' ').slice(0, 2).join(' '), // primeras 2 palabras
      price: p.max_price_mxn,
    }));
}

function computeGenderDistribution(products: ProductItem[]): GenderDistribution[] {
  const counts = { MEN: 0, WOMEN: 0, UNISEX: 0 };
  products.forEach(p => { counts[p.gender]++; });
  const result: GenderDistribution[] = [];
  if (counts.MEN > 0) result.push({ gender: 'MEN', count: counts.MEN, color: '#60a5fa' });
  if (counts.WOMEN > 0) result.push({ gender: 'WOMEN', count: counts.WOMEN, color: '#f87171' });
  if (counts.UNISEX > 0) result.push({ gender: 'UNISEX', count: counts.UNISEX, color: '#4ade80' });
  return result;
}

function computeStockAlerts(products: ProductItem[]): StockAlertItem[] {
  return [...products]
    .sort((a, b) => a.default_variant.stock_on_hand - b.default_variant.stock_on_hand)
    .map(p => ({
      productName: p.name,
      brandName: p.brand_name,
      variantName: p.default_variant.sku,
      stock: p.default_variant.stock_on_hand,
      isLow: p.default_variant.stock_on_hand <= 5,
    }));
}

// ==================== Hook ====================

export function useDashboard(): UseDashboardReturn {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDashboard = useCallback(async () => {
    try {
      setError(null);
      // 1. Login (si no hay token)
      let token = getAuthToken();
      if (!token) {
        token = await login('admin@perfumeseye.com', 'Admin2024!');
        setAuthToken(token);
      }

      // 2. Fetch en paralelo: products, brands, health
      const [productsRes, brandsRes, healthRes] = await Promise.all([
        getProducts(token!),
        getBrands(token!),
        getHealthReady(),
      ]);

      const products = productsRes.items;
      const brands = brandsRes.items;
      const dbStatus = healthRes.status === 'healthy' ? 'ok' : 'error';

      // 3. Computar datos derivados
      const kpis = computeKPIs(products, brands, dbStatus);
      const priceBars = computePriceBars(products);
      const genderDistribution = computeGenderDistribution(products);
      const stockAlerts = computeStockAlerts(products);

      setData({
        kpis,
        products,
        brands,
        priceBars,
        genderDistribution,
        stockAlerts,
      });
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Error desconocido';
      setError(msg);
      console.error('[useDashboard] Error:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  // Carga inicial
  useEffect(() => {
    fetchDashboard();
    // Auto-refresh cada 60 segundos
    const interval = setInterval(fetchDashboard, 60_000);
    return () => clearInterval(interval);
  }, [fetchDashboard]);

  return { data, loading, error, refresh: fetchDashboard };
}