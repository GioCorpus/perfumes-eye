import { RefreshCw, Sparkles, Loader2, AlertTriangle } from 'lucide-react';
import { Container } from '../ui';
import { KPICard } from './KPICard';
import { PriceBarChart } from './PriceBarChart';
import { GenderDonut } from './GenderDonut';
import { ProductTable } from './ProductTable';
import { BrandTable } from './BrandTable';
import { StockAlerts } from './StockAlerts';
import { useDashboard } from '../../hooks/useDashboard';
import type { DashboardKPIs } from '../../types/admin';

export function AdminDashboard() {
  const { data, loading, error, refresh } = useDashboard();
  const dbConnected = data?.kpis.dbStatus === 'ok';

  const kpiConfig = [
    { key: 'totalProducts' as keyof DashboardKPIs, icon: '📦', label: 'Total Productos', borderColor: 'accent' as const },
    { key: 'totalBrands' as keyof DashboardKPIs, icon: '🏷️', label: 'Total Marcas', borderColor: 'blue' as const },
    { key: 'featuredCount' as keyof DashboardKPIs, icon: '⭐', label: 'Destacados', sub: 'is_featured', borderColor: 'gold' as const },
    { key: 'newArrivalCount' as keyof DashboardKPIs, icon: '🆕', label: 'Nuevos', sub: 'is_new_arrival', borderColor: 'purple' as const },
    { key: 'avgPrice' as keyof DashboardKPIs, icon: '💰', label: 'Precio Promedio', sub: 'MXN', borderColor: 'green' as const, format: 'currency' as const },
    { key: 'maxPrice' as keyof DashboardKPIs, icon: '📈', label: 'Precio Máximo', sub: 'MXN', borderColor: 'red' as const, format: 'currency' as const },
    { key: 'minPrice' as keyof DashboardKPIs, icon: '📉', label: 'Precio Mínimo', sub: 'MXN', borderColor: 'blue' as const, format: 'currency' as const },
    { key: 'totalStock' as keyof DashboardKPIs, icon: '🏭', label: 'Stock Total', sub: 'unidades', borderColor: 'purple' as const },
    { key: 'dbStatus' as keyof DashboardKPIs, icon: '🗄️', label: 'Estado DB', borderColor: dbConnected ? 'green' as const : 'red' as const },
  ];

  const formatValue = (key: keyof DashboardKPIs, value: number) => {
    const cfg = kpiConfig.find(k => k.key === key);
    if (cfg?.format === 'currency') return `$${(value / 100).toLocaleString('es-MX', { minimumFractionDigits: 0 })}`;
    if (key === 'dbStatus') return dbConnected ? 'OK' : 'ERROR';
    return value.toLocaleString('es-MX');
  };

  if (loading && !data) {
    return (
      <div className="min-h-screen bg-admin-bg text-admin-text py-12">
        <Container size="xl"><div className="flex items-center justify-center h-64">
          <Loader2 className="h-10 w-10 animate-spin text-admin-accent" />
        </div></Container>
      </div>
    );
  }
  if (error && !data) {
    return (
      <div className="min-h-screen bg-admin-bg text-admin-text py-12">
        <Container size="xl"><div className="text-center py-12">
          <AlertTriangle className="h-16 w-16 mx-auto text-admin-red mb-4" />
          <h2 className="text-xl font-medium text-admin-text mb-2">Error al cargar el dashboard</h2>
          <p className="text-admin-text2 mb-6">{error}</p>
          <button onClick={refresh} className="inline-flex items-center gap-2 px-5 py-2.5 bg-admin-accent text-admin-bg font-medium rounded-lg hover:bg-admin-accent2 transition-colors">
            <RefreshCw className="h-4 w-4" /> Reintentar
          </button>
        </div></Container>
      </div>
    );
  }

  const kpis = data?.kpis;

  return (
    <div className="min-h-screen bg-admin-bg text-admin-text">
      <header className="sticky top-0 z-50 bg-admin-surface/95 backdrop-blur-sm border-b border-admin-border">
        <Container size="xl" as="section" className="h-16 flex items-center justify-between" aria-label="Dashboard Admin">
          <div className="flex items-center gap-3">
            <Sparkles className="h-7 w-7 text-admin-accent" aria-hidden="true" />
            <span className="font-display text-xl font-medium tracking-tight">Perfumes EYE Admin</span>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-admin-surface2 border border-admin-border">
              <span className={"w-2 h-2 rounded-full " + (dbConnected ? "bg-admin-green" : "bg-admin-red")} aria-hidden="true" />
              <span className="text-sm font-medium text-admin-text2">{dbConnected ? "Conectado" : "Desconectado"}</span>
            </div>
            <button onClick={refresh} disabled={loading} className="inline-flex items-center gap-2 px-4 py-2 bg-admin-surface2 border border-admin-border text-admin-text font-medium rounded-lg hover:bg-admin-border transition-colors disabled:opacity-50" aria-label="Actualizar datos">
              <RefreshCw className={(loading ? "animate-spin " : "") + "h-4 w-4"} /> <span>Actualizar</span>
            </button>
          </div>
        </Container>
      </header>

      <main className="py-8">
        <Container size="xl">
          <section aria-labelledby="kpi-heading" className="mb-8">
            <h2 id="kpi-heading" className="sr-only">Indicadores Clave</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
              {kpiConfig.map(cfg => (
                <KPICard key={cfg.key} icon={cfg.icon} value={kpis ? (cfg.key === 'dbStatus' ? formatValue(cfg.key, 0) : formatValue(cfg.key, kpis[cfg.key])) : "—"} label={cfg.label} sub={cfg.sub} borderColor={cfg.borderColor} />
              ))}
            </div>
          </section>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <PriceBarChart data={data?.priceBars ?? []} />
            <GenderDonut data={data?.genderDistribution ?? []} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <ProductTable products={data?.products ?? []} />
            <BrandTable brands={data?.brands ?? []} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2"><StockAlerts items={data?.stockAlerts ?? []} /></div>
            <div className="bg-admin-surface border-2 border-admin-gold rounded-xl p-6">
              <h3 className="text-admin-gold font-display text-lg mb-3 flex items-center gap-2"><Sparkles className="h-5 w-5" /> Análisis</h3>
              <div className="text-admin-text2 text-sm space-y-3">
                <p><strong className="text-admin-text">Catálogo:</strong> {data?.products?.length ?? 0} productos activos en {data?.brands?.length ?? 0} marcas ({data?.brands?.filter(b => b.origin_type === "ARABIAN").length ?? 0} árabes, {data?.brands?.filter(b => b.origin_type === "DESIGNER").length ?? 0} diseñador).</p>
                <p><strong className="text-admin-text">Precio:</strong> Promedio `${((data?.kpis.avgPrice ?? 0) / 100).toLocaleString("es-MX")}` MXN · Rango `${((data?.kpis.minPrice ?? 0) / 100).toLocaleString("es-MX")}` – `${((data?.kpis.maxPrice ?? 0) / 100).toLocaleString("es-MX")}` MXN.</p>
                <p><strong className="text-admin-text">Stock:</strong> {data?.kpis.totalStock ?? 0} unidades totales · {data?.stockAlerts?.filter(s => s.isLow).length ?? 0} variantes con stock ≤ 5 (requieren reposición).</p>
                <p><strong className="text-admin-text">Género:</strong> {data?.genderDistribution?.map(g => `${g.count} ${g.gender === "MEN" ? "H" : g.gender === "WOMEN" ? "M" : "U"}`).join(" · ") || "—"}</p>
                <p className="pt-2 border-t border-admin-border text-admin-text3">Actualizado: {new Date().toLocaleString("es-MX")}</p>
              </div>
            </div>
          </div>
        </Container>
      </main>
    </div>
  );
}