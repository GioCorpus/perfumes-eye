import { useState, useMemo, useCallback } from 'react';
import { X, ChevronLeft, ChevronRight } from 'lucide-react';
import { FragranceCard } from '../components/products/FragranceCard';
import { Skeleton } from '../components/ui';
import { useProducts } from '../hooks/useProducts';
import { Button } from '../components/ui/Button';
import { mapProductToCard } from '../hooks/useProducts';

export function CatalogPage() {
  const { products: allProducts, loading, error, retry } = useProducts(50);
  const [genderFilter, setGenderFilter] = useState<string>('ALL');
  const [typeFilter, setTypeFilter] = useState<string>('ALL');
  const [currentPage, setCurrentPage] = useState(1);

  const filtered = useMemo(() => {
    return allProducts.filter((p) => {
      const genderMatch = genderFilter === 'ALL' || p.gender === genderFilter;
      const typeMatch = typeFilter === 'ALL' || p.brand_origin_type === typeFilter;
      return genderMatch && typeMatch;
    });
  }, [allProducts, genderFilter, typeFilter]);

  const hasActiveFilters = genderFilter !== 'ALL' || typeFilter !== 'ALL';

  // Pagination logic (client-side for now, will be API-driven later)
  const ITEMS_PER_PAGE = 12;
  const paginatedProducts = useMemo(() => {
    const start = (currentPage - 1) * ITEMS_PER_PAGE;
    return filtered.slice(start, start + ITEMS_PER_PAGE);
  }, [filtered, currentPage]);

  const handlePageChange = useCallback((page: number) => {
    setCurrentPage(page);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, []);

  const totalPagesCalc = Math.max(1, Math.ceil(filtered.length / ITEMS_PER_PAGE));
  return (
    <div className="flex flex-col min-h-[calc(100vh-4rem)]">
      {/* Page Header */}
      <section className="relative bg-gradient-to-b from-[var(--color-surface)] via-[var(--color-surface-light)] to-[var(--color-surface)] py-16 lg:py-24">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto">
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-[var(--color-text)] mb-4">
              Catálogo <span className="text-[var(--color-champagne)]">Completo</span>
            </h1>
            <p className="text-lg sm:text-xl text-[var(--color-text-muted)] mb-8">
              Explora nuestra colección curada de fragancias árabes auténticas y perfumes de diseñador.
              Filtra por género y origen para encontrar tu fragancia perfecta.
            </p>
            {hasActiveFilters && (
              <div className="inline-flex items-center gap-2 px-4 py-2 bg-[var(--color-champagne-subtle)] rounded-full text-[var(--color-ink)] text-sm font-medium">
                <span>Filtros activos: </span>
                {genderFilter !== 'ALL' && (
                  <span className="flex items-center gap-1">
                    {genderFilter === 'MEN' && 'Hombre'}
                    {genderFilter === 'WOMEN' && 'Mujer'}
                    {genderFilter === 'UNISEX' && 'Unisex'}
                    <Button
                      variant="ghost"
                      size="sm"
                      className="p-0.5 h-6 w-6 min-w-0"
                      onClick={() => setGenderFilter('ALL')}
                      aria-label="Quitar filtro de género"
                    >
                      <X className="h-4 w-4" aria-hidden="true" />
                    </Button>
                  </span>
                )}
                {typeFilter !== 'ALL' && (
                  <span className="flex items-center gap-1">
                    {typeFilter === 'ARABIAN' && 'Árabe'}
                    {typeFilter === 'DESIGNER' && 'Diseñador'}
                    <Button
                      variant="ghost"
                      size="sm"
                      className="p-0.5 h-6 w-6 min-w-0"
                      onClick={() => setTypeFilter('ALL')}
                      aria-label="Quitar filtro de origen"
                    >
                      <X className="h-4 w-4" aria-hidden="true" />
                    </Button>
                  </span>
                )}
                <Button
                  variant="ghost"
                  size="sm"
                  className="p-0.5 h-6 w-6 min-w-0 ml-2"
                  onClick={() => { setGenderFilter('ALL'); setTypeFilter('ALL'); }}
                  aria-label="Limpiar todos los filtros"
                >
                  Limpiar
                </Button>
              </div>
            )}
          </div>
        </div>
      </section>
      {/* Results Summary & Filters Bar - Sticky on scroll */}
      <div className="sticky top-16 z-40 bg-[var(--color-surface)]/95 backdrop-blur-sm border-b border-[var(--color-border)]">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 py-4">
            {/* Results Count */}
            <div className="flex items-center gap-4 text-sm">
              <span className="text-[var(--color-text-muted)]">
                Mostrando <span className="font-medium text-[var(--color-ink)]">{paginatedProducts.length}</span> de {' '}
                <span className="font-medium text-[var(--color-ink)]">{filtered.length}</span> productos
              </span>
              {hasActiveFilters && (
                <span className="inline-flex items-center gap-1 px-2 py-1 bg-[var(--color-champagne-subtle)] rounded-full text-[var(--color-ink)] text-xs font-medium">
                  Filtros activos
                </span>
              )}
            </div>

            {/* Filter Controls */}
            <div className="flex flex-col sm:flex-row gap-3 w-full sm:w-auto">
              {/* Gender Filter */}
              <div className="flex items-center gap-2" role="group" aria-label="Filtrar por género">
                <label htmlFor="gender-filter" className="sr-only">Género</label>
                <select
                  id="gender-filter"
                  value={genderFilter}
                  onChange={(e) => { setGenderFilter(e.target.value); setCurrentPage(1); }}
                  className="appearance-none bg-[var(--color-surface)] border border-[var(--color-border)] text-[var(--color-ink)] text-sm px-3 py-2 rounded-md focus:outline-none focus:ring-2 focus:ring-[var(--color-champagne)] focus:border-[var(--color-champagne)] cursor-pointer min-w-[150px]"
                  aria-label="Filtrar por género"
                >
                  <option value="ALL">Todos</option>
                  <option value="MEN">Hombre</option>
                  <option value="WOMEN">Mujer</option>
                  <option value="UNISEX">Unisex</option>
                </select>
              </div>

              {/* Origin/Type Filter */}
              <div className="flex items-center gap-2" role="group" aria-label="Filtrar por tipo de marca">
                <label htmlFor="type-filter" className="sr-only">Tipo de marca</label>
                <select
                  id="type-filter"
                  value={typeFilter}
                  onChange={(e) => { setTypeFilter(e.target.value); setCurrentPage(1); }}
                  className="appearance-none bg-[var(--color-surface)] border border-[var(--color-border)] text-[var(--color-ink)] text-sm px-3 py-2 rounded-md focus:outline-none focus:ring-2 focus:ring-[var(--color-champagne)] focus:border-[var(--color-champagne)] cursor-pointer min-w-[150px]"
                  aria-label="Filtrar por tipo de marca"
                >
                  <option value="ALL">Todos</option>
                  <option value="ARABIAN">Árabe</option>
                  <option value="DESIGNER">Diseñador</option>
                </select>
              </div>
            </div>
          </div>
        </div>
      </div>
      {/* Products Grid */}
      <section id="catalog" className="flex-1 py-12 bg-[var(--color-surface)]" aria-label="Catálogo de productos">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6" aria-busy="true" aria-label="Cargando productos">
              {[...Array(8)].map((_, i) => (
                <Skeleton key={i} variant="card" />
              ))}
            </div>
          ) : error ? (
            <div className="col-span-full flex flex-col items-center justify-center py-16 text-center gap-4" role="alert">
              <span className="text-5xl">⚠️</span>
              <h3 className="text-lg font-semibold text-[var(--color-text)]">
                No se pudieron cargar los productos
              </h3>
              <p className="text-[var(--color-text-muted)] text-sm max-w-md">{error}</p>
              <Button variant="primary" onClick={retry} className="mt-2">
                Reintentar
              </Button>
            </div>
          ) : filtered.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-[var(--color-text-muted)]">No se encontraron productos con los filtros seleccionados.</p>
              {hasActiveFilters && (
                <Button
                  variant="outline"
                  className="mt-4"
                  onClick={() => { setGenderFilter('ALL'); setTypeFilter('ALL'); }}
                >
                  Limpiar filtros
                </Button>
              )}
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {paginatedProducts.map((product) => (
                  <FragranceCard
                    key={product.id}
                    {...mapProductToCard(product)}
                  />
                ))}
              </div>

              {/* Pagination */}
              {totalPagesCalc > 1 && (
                <nav className="mt-10 flex items-center justify-center gap-2" aria-label="Paginación">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handlePageChange(currentPage - 1)}
                    disabled={currentPage === 1}
                    aria-label="Página anterior"
                    aria-disabled={currentPage === 1}
                  >
                    <ChevronLeft className="h-4 w-4" aria-hidden="true" />
                  </Button>
                  <span className="px-4 text-sm text-[var(--color-text-muted)]" aria-live="polite">
                    Página {currentPage} de {totalPagesCalc}
                  </span>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handlePageChange(currentPage + 1)}
                    disabled={currentPage === totalPagesCalc}
                    aria-label="Página siguiente"
                    aria-disabled={currentPage === totalPagesCalc}
                  >
                    <ChevronRight className="h-4 w-4" aria-hidden="true" />
                  </Button>
                </nav>
              )}
            </>
          )}
        </div>
      </section>
    </div>
  );
}