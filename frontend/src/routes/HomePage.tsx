import { useState } from 'react';
import { Sparkles, Shield, Truck, Crown, MessageCircle } from 'lucide-react';
import { FragranceCard } from '../components/products/FragranceCard';
import { Skeleton } from '../components/ui';
import { useProducts } from '../hooks/useProducts';

export function HomePage() {
  const features = [
    {
      icon: Sparkles,
      title: 'Fragancias Auténticas',
      description: 'Perfumes árabes y de diseñador 100% originales, verificados y certificados.',
    },
    {
      icon: Shield,
      title: 'Compra Segura',
      description: 'Plataforma protegida con pagos seguros y garantía de autenticidad.',
    },
    {
      icon: Truck,
      title: 'Envíos a Todo México',
      description: 'Entrega nacional rápida y confiable con seguimiento en tiempo real.',
    },
    {
      icon: Crown,
      title: 'Experiencia Luxury',
      description: 'Diseño premium y atención personalizada para amantes de la perfumería.',
    },
  ];

  const { products: allProducts, loading, error } = useProducts(50);
  const [genderFilter, setGenderFilter] = useState<string>('ALL');
  const [typeFilter, setTypeFilter] = useState<string>('ALL');

  const filtered = allProducts.filter(p => {
    const genderMatch = genderFilter === 'ALL' || p.gender === genderFilter;
    const typeMatch = typeFilter === 'ALL' || p.brand_origin_type === typeFilter;
    return genderMatch && typeMatch;
  });

  return (
    <div className="flex flex-col">
      {/* Hero Section */}
      <section className="relative min-h-[90vh] flex items-center justify-center overflow-hidden bg-gradient-to-b from-surface via-surface-light to-surface">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--color-primary)_0%,_transparent_70%)] opacity-50" />
        <div className="absolute inset-0 bg-[url('data:image/svg+xml,%3Csvg width=%2260%22 height=%2260%22 viewBox=%220 0 60 60%22 xmlns=%22http://www.w3.org/2000/svg%22%3E%3Cg fill=%22none%22 fill-rule=%22evenodd%22%3E%3Cg fill=%22%23d4a843%22 fill-opacity=%220.03%22%3E%3Cpath d=%22M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2V6h4V4H6z%22/%3E%3C/g%3E%3C/g%3E%3C/svg%3E')] opacity-30" />

        <div className="relative mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20 text-center">
          <div className="max-w-3xl mx-auto">
            <Sparkles className="mx-auto h-16 w-16 text-gold mb-6" aria-hidden="true" />
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-text mb-6">
              Perfumes <span className="text-gold">EYE</span>
            </h1>
            <p className="text-lg sm:text-xl text-text-muted mb-8 max-w-2xl mx-auto">
              Tu destino exclusivo para fragancias árabes auténticas y perfumes de diseñador en México.
              Calidad verificada, envíos nacionales y experiencia luxury.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <a
                href="#catalog"
                className="inline-flex items-center justify-center gap-2 px-8 py-3 bg-accent text-text font-semibold rounded-lg hover:bg-accent-light transition-colors"
              >
                Explorar Catálogo
              </a>
              <a
                href="/health"
                className="inline-flex items-center justify-center gap-2 px-8 py-3 border border-border text-text font-semibold rounded-lg hover:bg-border transition-colors"
              >
                Estado del Sistema
              </a>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20 bg-surface-light">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-text mb-4">Por qué elegir Perfumes EYE</h2>
            <p className="text-text-muted max-w-2xl mx-auto">Comprometidos con la autenticidad y la excelencia en cada fragancia que entregamos.</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature) => (
              <article
                key={feature.title}
                className="group p-6 rounded-xl bg-surface border border-border hover:border-gold/50 transition-all duration-300"
              >
                <div className="inline-flex items-center justify-center w-14 h-14 rounded-lg bg-gold/10 text-gold mb-4 group-hover:bg-gold/20 transition-colors">
                  <feature.icon className="h-7 w-7" aria-hidden="true" />
                </div>
                <h3 className="text-lg font-semibold text-text mb-2">{feature.title}</h3>
                <p className="text-text-muted">{feature.description}</p>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* Catalog Section */}
      <section id="catalog" className="py-20 bg-surface">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl sm:text-4xl font-bold text-text mb-4">Nuestro Catálogo</h2>
            <p className="text-text-muted max-w-2xl mx-auto">Fragancias árabes y de diseñador auténticas</p>
          </div>

          {/* Filters */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center mb-10 flex-wrap">
            <div className="flex items-center gap-2 flex-wrap" role="group" aria-label="Filtrar por género">
              {['ALL', 'MEN', 'WOMEN', 'UNISEX'].map((g) => (
                <button
                  key={g}
                  onClick={() => setGenderFilter(g)}
                  className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                    genderFilter === g
                      ? 'bg-accent text-text'
                      : 'border border-border text-text-muted hover:border-gold/50 hover:text-text'
                  }`}
                >
                  {g === 'ALL' ? 'Todos' : g === 'MEN' ? 'Hombre' : g === 'WOMEN' ? 'Mujer' : 'Unisex'}
                </button>
              ))}
            </div>

            <div className="flex items-center gap-2 flex-wrap" role="group" aria-label="Filtrar por tipo de marca">
              {['ALL', 'ARABIAN', 'DESIGNER'].map((t) => (
                <button
                  key={t}
                  onClick={() => setTypeFilter(t)}
                  className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                    typeFilter === t
                      ? 'bg-accent text-text'
                      : 'border border-border text-text-muted hover:border-gold/50 hover:text-text'
                  }`}
                >
                  {t === 'ALL' ? 'Todos' : t === 'ARABIAN' ? 'Árabe' : 'Diseñador'}
                </button>
              ))}
            </div>
          </div>

          {/* Products Grid */}
          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6" aria-busy="true">
              {[...Array(8)].map((_, i) => (
                <Skeleton key={i} variant="card" />
              ))}
            </div>
          ) : error ? (
            <div className="text-center py-12 bg-surface-light rounded-xl border border-border">
              <p className="text-red mb-4">{error}</p>
              <button
                onClick={() => window.location.reload()}
                className="inline-flex items-center justify-center gap-2 px-6 py-3 bg-accent text-text font-semibold rounded-lg hover:bg-accent-light transition-colors"
              >
                Reintentar
              </button>
            </div>
          ) : filtered.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-text-muted">No se encontraron productos con los filtros seleccionados.</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
              {filtered.map((product) => {
                const variant = product.default_variant;
                const price = variant?.price_mxn ? variant.price_mxn / 100 : product.min_price_mxn / 100;
                const originalPrice = variant?.compare_at_price_mxn && variant.compare_at_price_mxn > 0
                  ? variant.compare_at_price_mxn / 100
                  : undefined;
                const image = product.primary_image_url && !product.primary_image_url.includes('example.com')
                  ? product.primary_image_url
                  : undefined;

                return (
                  <FragranceCard
                    key={product.id}
                    name={product.name}
                    brand={product.brand_name}
                    price={price}
                    originalPrice={originalPrice}
                    image={image}
                    inventoryType={
                      variant?.inventory_source === 'OWN_STOCK'
                        ? 'own_stock'
                        : variant?.inventory_source === 'SUPPLIER_STOCK'
                          ? 'supplier_stock'
                          : 'made_to_order'
                    }
                    onClick={() => {}}
                    onAddToCart={() => {}}
                    onFavoriteToggle={() => {}}
                  />
                );
              })}
            </div>
          )}
        </div>
      </section>

      {/* CTA Section - Replaces "Listo para comenzar" */}
      <section className="py-20 bg-surface-light">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl sm:text-4xl font-bold text-text mb-4">¿No encontraste tu fragancia?</h2>
          <p className="text-text-muted mb-8 max-w-2xl mx-auto">
            Contáctanos por WhatsApp y te asesoramos personalmente
          </p>
          <a
            href="https://wa.me/526861234567"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center justify-center gap-2 px-8 py-3 bg-green text-white font-semibold rounded-lg hover:bg-green/90 transition-colors"
          >
            <MessageCircle className="h-5 w-5" aria-hidden="true" />
            Consultar por WhatsApp
          </a>
        </div>
      </section>
    </div>
  );
}
