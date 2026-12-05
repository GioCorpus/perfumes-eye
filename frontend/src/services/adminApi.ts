import axios, { AxiosError } from 'axios';
import type { LoginResponse, ProductItem, BrandItem, HealthStatus } from '../types/admin';

const API_BASE = '/api/v1';

/** Cliente axios configurado con base URL */
const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
  timeout: 10000,
});

/** Token JWT en memoria + sessionStorage (para persistencia entre recargas) */
let authToken: string | null = null;

function getStoredToken(): string | null {
  if (typeof window !== 'undefined') {
    return sessionStorage.getItem('admin_token');
  }
  return null;
}

function setStoredToken(token: string | null) {
  if (typeof window !== 'undefined') {
    if (token) sessionStorage.setItem('admin_token', token);
    else sessionStorage.removeItem('admin_token');
  }
}

export function setAuthToken(token: string | null) {
  authToken = token;
  setStoredToken(token);
}

export function getAuthToken(): string | null {
  if (!authToken) {
    authToken = getStoredToken();
  }
  return authToken;
}

/** Interceptor para agregar Authorization header */
api.interceptors.request.use((config) => {
  if (authToken) {
    config.headers.Authorization = `Bearer ${authToken}`;
  }
  return config;
});

/** Interceptor para manejar 401 (token expirado) */
let isRefreshing = false;
api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as any;
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      if (!isRefreshing) {
        isRefreshing = true;
        try {
          // Intentar re-login automático
          const token = await login('admin@perfumeseye.com', 'Admin2024!');
          setAuthToken(token);
          isRefreshing = false;
          // Reintentar request original
          return api(originalRequest);
        } catch {
          isRefreshing = false;
          setAuthToken(null);
          // Redirigir a login si falla
          if (typeof window !== 'undefined') {
            window.location.href = '/login';
          }
        }
      }
    }
    return Promise.reject(error);
  }
);

// ==================== API Functions ====================

/** Login admin → retorna JWT */
export async function login(email: string, password: string): Promise<string> {
  const res = await axios.post<LoginResponse>(`${API_BASE}/auth/login`, { email, password });
  return res.data.access_token;
}

/** GET /products?page_size=50 */
export async function getProducts(token: string): Promise<{ items: ProductItem[]; total: number }> {
  const res = await axios.get<{ items: ProductItem[]; total: number }>(`${API_BASE}/products`, {
    params: { page_size: 50 },
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

/** GET /admin/brands?page_size=50 (requiere auth) */
export async function getBrands(token: string): Promise<{ items: BrandItem[]; total: number }> {
  const res = await axios.get<{ items: BrandItem[]; total: number }>(`${API_BASE}/admin/brands`, {
    params: { page_size: 50 },
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

/** GET /health/ready - estado de DB */
export async function getHealthReady(): Promise<HealthStatus> {
  const res = await axios.get<HealthStatus>('/health/ready');
  return res.data;
}