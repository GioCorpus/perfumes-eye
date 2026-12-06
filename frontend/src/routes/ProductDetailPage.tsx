import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Heart, ShoppingBag, Truck, Shield, RotateCcw, MessageCircle, Star, Package } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Container } from '../components/ui/Container';
import { formatMXN, getInventoryLabel, getGenderLabel, getOriginTypeLabel } from '../services/productApi';
import { useProduct } from '../hooks/useProduct';

const PRODUCT_IMAGES: Record<string, string> = {
  'chanel-no-5': 'https://images.unsplash.com/photo-1541643600914-78b084683702?w=800&q=80',
  'dior-sauvage': 'https://images.unsplash.com/photo-1547887537-6158d64c35b3?w=800&q=80',
  'armani-acqua-di-gio': 'https://images.unsplash.com/photo-1619994403073-2cec844b8e63?w=800&q=80',
  'versace-bright-crystal': 'https://images.unsplash.com/photo-1587017539504-67cfbddac569?w=800&q=80',
  'carolina-herrera-good-girl': 'https://images.unsplash.com/photo-1592945403407-9caf930b4f2b?w=800&q=80',
};

const OLFACTORY_ICONS = {
  'chanel-no-5': 'https://images.unsplash.com/photo-1541643600914-78b084683702?w=800&q=80',
  'dior-sauvage': 'https://images.unsplash.com/photo-1547887537-6158d64c35b3?w=800&q=80',
  'armani-acqua-di-gio': 'https://images.unsplash.com/photo-1619994403073-2cec844b8e63?w=800&q=80',
  'versace-bright-crystal': 'https://images.unsplash.com/photo-1587017539504-67cfbddac569?w=800&q=80',
  'carolina-herrera-good-girl': 'https://images.unsplash.com/photo-1592945403407-9caf930b4f2b?w=800&q=80',
};

const OLFACTORY_ICONS = {
  top: '🌿',
  heart: '🌸',
  base: '🌲',
};

function ImageGallery({ images, selectedIndex, onSelect }: { images: string[]; selectedIndex: number; onSelect: (i: number) => void }) {
  const currentImage = images[selectedIndex] || images[0];

  return (
    <div className="relative">
      <div className="aspect-square bg-surface-alt rounded-xl overflow-hidden relative">
        <img
          src={currentImage}
          alt={"Imagen " + (selectedIndex + 1) + " del producto"}
          className="w-full h-full object-cover transition-opacity duration-300"
          loading="eager"
        />
      </div>

      {images.length > 1 && (
        <div className="flex gap-3 mt-4 overflow-x-auto pb-2">
          {images.map((img, i) => (
            <button
              key={i}
              onClick={() => onSelect(i)}
              className={"flex-shrink-0 w-20 h-20 rounded-lg overflow-hidden border-2 transition-all " +
                (i === selectedIndex
                  ? "border-champagne ring-2 ring-champagne/20"
                  : "border-transparent hover:border-border")}
              aria-label={"Ver imagen " + (i + 1)}
              aria-current={i === selectedIndex ? "true" : "false"}
            >
              <img src={img} alt={"Miniatura " + (i + 1)} className="w-full h-full object-cover" />
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

function VariantSelector({ variants, selectedVariantId, onSelect }: { variants: any[]; selectedVariantId: number | null; onSelect: (id: number) => void }) {
  if (variants.length <= 1) return null;

  return (
    <div className="space-y-3">
      <label className="font-ui text-sm font-medium text-ink">Presentación</label>
      <div className="flex flex-wrap gap-2" role="radiogroup" aria-label="Seleccionar presentación">
        {variants.filter(v => v.is_active).map((variant) => (
          <button
            key={variant.id}
            onClick={() => onSelect(variant.id)}
            className={"px-4 py-3 rounded-lg border-2 transition-all text-sm font-medium min-w-[100px] " +
              (variant.id === selectedVariantId
                ? "border-champagne bg-champagne/10 text-champagne"
                : "border-border bg-white text-ink hover:border-champagne/50")}
            role="radio"
            aria-checked={variant.id === selectedVariantId}
          >
            <div className="font-medium">{variant.name}</div>
            {variant.size_ml && <div className="text-xs text-muted">{variant.size_ml} ml</div>}
            {variant.is_tester && <div className="text-xs text-muted">Tester</div>}
          </button>
        ))}
      </div>
    </div>
  );
}

function OlfactoryPyramid({ topNotes, heartNotes, baseNotes }: { topNotes?: string | null; heartNotes?: string | null; baseNotes?: string | null }) {
  const notes = [
    { label: "Notas de salida", icon: OLFACTORY_ICONS.top, notes: topNotes, color: "text-green-700 bg-green-50 border-green-200" },
    { label: "Notas de corazón", icon: OLFACTORY_ICONS.heart, notes: heartNotes, color: "text-pink-700 bg-pink-50 border-pink-200" },
    { label: "Notas de fondo", icon: OLFACTORY_ICONS.base, notes: baseNotes, color: "text-amber-800 bg-amber-50 border-amber-200" },
  ].filter(n => n.notes);

  if (notes.length === 0) return null;

  return (
    <section className="py-8 border-t border-border">
      <h2 className="font-display text-xl font-medium text-ink mb-6">Pirámide Olfativa</h2>
      <div className="grid md:grid-cols-3 gap-4">
        {notes.map(({ label, icon, notes: noteText, color }) => (
          <div key={label} className={"p-5 rounded-xl border " + color}>
            <div className="flex items-center gap-2 mb-3">
              <span className="text-2xl">{icon}</span>
              <h3 className="font-ui font-medium text-sm uppercase tracking-wide">{label}</h3>
            </div>
            <p className="text-sm text-muted/80 whitespace-pre-line">{noteText}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

function InventoryBadge({ source, leadTimeDays }: { source: "OWN_STOCK" | "SUPPLIER_STOCK" | "MADE_TO_ORDER"; leadTimeDays: number | null }) {
  const { label, variant } = getInventoryLabel(source);

  return (
    <div className="flex items-center gap-3 p-4 bg-surface-alt rounded-xl">
      <Package className="h-5 w-5 text-champagne flex-shrink-0" aria-hidden="true" />
      <div>
        <Badge variant={variant} size="md" className="text-sm">
          {label}
        </Badge>
        {source !== "OWN_STOCK" && leadTimeDays && (
          <p className="text-xs text-muted mt-1">Tiempo estimado: {leadTimeDays} días hábiles</p>
        )}
      </div>
    </div>
  );
}

function RelatedProducts({ products }: { products: any[] }) {
  if (!products.length) return null;

  return (
    <section className="py-8 border-t border-border">
      <div className="flex items-center justify-between mb-6">
        <h2 className="font-display text-xl font-medium text-ink">También te puede interesar</h2>
      </div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {products.map((product) => (
          <Link
            key={product.id}
            to={"/producto/" + product.slug}
            className="group bg-white border border-border rounded-xl overflow-hidden transition-all hover:shadow-lg hover:border-champagne/50"
          >
            <div className="aspect-square bg-surface-alt relative overflow-hidden">
              {PRODUCT_IMAGES[product.slug] && (
                <img
                  src={PRODUCT_IMAGES[product.slug]}
                  alt={product.name}
                  className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                  loading="lazy"
                />
              )}
            </div>
            <div className="p-4 space-y-1">
              <p className="font-ui text-xs font-medium text-champagne uppercase tracking-wide">{product.brand_name}</p>
              <h3 className="font-display text-sm font-medium text-ink line-clamp-1">{product.name}</h3>
              <span className="font-ui text-sm font-semibold text-ink">{formatMXN(product.min_price_mxn)}</span>
            </div>
          </Link>
        ))}
export function ProductDetailPage() {
  const navigate = useNavigate();
  const slug = new URLSearchParams(window.location.search).get("slug") || "";
  const { product, relatedProducts, loading, error } = useProduct(slug);
  const [selectedImageIndex, setSelectedImageIndex] = useState(0);
  const [selectedVariantId, setSelectedVariantId] = useState<number | null>(null);
  const [isFavorite, setIsFavorite] = useState(false);

  if (product && !selectedVariantId && product.variants.length > 0) {
    const defaultVariant = product.variants.find(v => v.is_default) || product.variants[0];
    setSelectedVariantId(defaultVariant.id);
  }

  const currentVariant = product?.variants.find(v => v.id === selectedVariantId) || product?.default_variant;
  const productImages = product?.images?.map(img => img.url).filter(Boolean) || [];
  const displayImages = productImages.length > 0 ? productImages : (PRODUCT_IMAGES[product?.slug || ""] ? [PRODUCT_IMAGES[product?.slug || ""]] : []);

  if (loading) {
    return (
      <Container className="py-12">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-10 w-10 border-3 border-champagne border-t-transparent" />
        </div>
      </Container>
    );
  }

  if (error || !product) {
    return (
      <Container className="py-12 text-center">
        <div className="max-w-md mx-auto">
          <div className="text-6xl mb-4">🔍</div>
          <h1 className="font-display text-2xl font-medium text-ink mb-2">Producto no encontrado</h1>
          <p className="text-muted mb-6">{error || "El producto que buscas no existe o ha sido desactivado."}</p>
          <Button onClick={() => navigate("/")} variant="champagne">
            Volver al inicio
          </Button>
        </div>
      </Container>
    );
  }

  const originLabel = getOriginTypeLabel(product.brand_origin_type);

  return (
    <article className="min-h-screen bg-white">
      {/* Breadcrumb */}
      <nav className="border-b border-border bg-surface" aria-label="Breadcrumb">
        <Container className="py-4">
          <ol className="flex items-center gap-2 text-sm font-ui">
            <li><Link to="/" className="text-muted hover:text-ink transition">Inicio</Link></li>
            <li className="text-muted">/</li>
            <li><Link to="/catalogo" className="text-muted hover:text-ink transition">Catálogo</Link></li>
            <li className="text-muted">/</li>
            <li><Link to={"/catalogo?type=" + product.brand_origin_type.toLowerCase()} className="text-muted hover:text-ink transition capitalize">{product.brand_origin_type.toLowerCase()}</Link></li>
            <li className="text-muted">/</li>
            <li className="text-ink font-medium truncate max-w-[200px]" aria-current="page">{product.name}</li>
          </ol>
        </Container>
      </nav>

      {/* Main Content */}
      <Container className="py-8 md:py-12">
        <div className="grid lg:grid-cols-2 gap-8 lg:gap-12">
          {/* Left: Image Gallery */}
            {/* Badges */}
            <div className="flex items-center gap-3 flex-wrap">
              <Badge variant="outline" size="sm" className={originLabel.color}>
                {originLabel.label}
              </Badge>
              <Badge variant="muted" size="sm">{getGenderLabel(product.gender)}</Badge>
              {product.is_featured && <Badge variant="champagne" size="sm">⭐ Destacado</Badge>}
              {product.is_new_arrival && <Badge variant="default" size="sm">🆕 Nuevo</Badge>}
            </div>

            {/* Title */}
            <h1 className="font-display text-3xl md:text-4xl font-medium text-ink leading-tight">{product.name}</h1>

            {/* Brand */}
            <p className="font-ui text-lg text-muted">{product.brand_name}</p>

            {/* Rating */}
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-1">
                <Star className="h-5 w-5 fill-champagne text-champagne" aria-hidden="true" />
                <span className="font-ui text-lg font-medium text-ink">4.8</span>
              </div>
              <span className="font-ui text-sm text-muted">(124 reseñas)</span>
            </div>

            {/* Price & Variant Selector */}
            <div className="border-t border-border pt-6 space-y-4">
              <div className="flex items-baseline gap-3 flex-wrap">
                <span className="font-ui text-3xl font-semibold text-ink tabular-nums">
                  {formatMXN(currentVariant?.price_mxn || product.min_price_mxn)}
                </span>
                {currentVariant?.compare_at_price_mxn && currentVariant.compare_at_price_mxn > currentVariant.price_mxn && (
                  <span className="font-ui text-xl text-muted line-through">
                    {formatMXN(currentVariant.compare_at_price_mxn)}
                  </span>
                )}
              </div>

              <VariantSelector
                variants={product.variants}
                selectedVariantId={selectedVariantId}
                onSelect={setSelectedVariantId}
              />

              {currentVariant && (
                <InventoryBadge
                  source={currentVariant.inventory_source}
                  leadTimeDays={currentVariant.lead_time_days}
                />
              )}
            </div>

            {/* Action Buttons */}
            <div className="flex flex-col sm:flex-row gap-3 pt-2 border-t border-border">
              <Button
                variant="champagne"
                size="lg"
                className="flex-1 flex items-center justify-center gap-2"
                onClick={() => {}}
              >
                <ShoppingBag className="h-5 w-5" aria-hidden="true" />
                Agregar al carrito
              </Button>
              <Button
                variant="outline"
                size="lg"
                className="flex-1 flex items-center justify-center gap-2"
                onClick={() => {}}
              >
                <MessageCircle className="h-5 w-5" aria-hidden="true" />
        {/* Description */}
        {product.description && (
          <section className="py-12 border-t border-border">
            <h2 className="font-display text-xl font-medium text-ink mb-4">Descripción</h2>
            <div className="prose prose-muted max-w-none text-muted/80 whitespace-pre-line">
              {product.description}
            </div>
          </section>
        )}

        {/* Olfactory Pyramid */}
        <OlfactoryPyramid
          topNotes={product.top_notes}
          heartNotes={product.heart_notes}
          baseNotes={product.base_notes}
        />

        {/* Product Details */}
        <section className="py-8 border-t border-border">
          <h2 className="font-display text-xl font-medium text-ink mb-6">Detalles del producto</h2>
          <dl className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div className="flex justify-between p-3 bg-surface-alt rounded-lg">
              <dt className="text-muted">SKU</dt>
              <dd className="font-mono font-medium text-ink">{currentVariant?.sku || product.default_variant?.sku}</dd>
            </div>
            <div className="flex justify-between p-3 bg-surface-alt rounded-lg">
              <dt className="text-muted">Concentración</dt>
              <dd className="font-medium text-ink">{product.concentration || "Eau de Parfum"}</dd>
            </div>
            <div className="flex justify-between p-3 bg-surface-alt rounded-lg">
              <dt className="text-muted">Familia olfativa</dt>
              <dd className="font-medium text-ink">{product.olfactory_family || "No especificada"}</dd>
            </div>
            <div className="flex justify-between p-3 bg-surface-alt rounded-lg">
              <dt className="text-muted">Género</dt>
              <dd className="font-medium text-ink capitalize">{getGenderLabel(product.gender).toLowerCase()}</dd>
            </div>
            <div className="flex justify-between p-3 bg-surface-alt rounded-lg">
              <dt className="text-muted">Marca</dt>
              <dd className="font-medium text-ink">{product.brand_name}</dd>
            </div>
            <div className="flex justify-between p-3 bg-surface-alt rounded-lg">
              <dt className="text-muted">Origen</dt>
              <dd className="font-medium text-ink capitalize">{product.brand_origin_type.toLowerCase()}</dd>
            </div>
            {currentVariant?.size_ml && (
              <div className="flex justify-between p-3 bg-surface-alt rounded-lg">
                <dt className="text-muted">Tamaño</dt>
                <dd className="font-medium text-ink">{currentVariant.size_ml} ml</dd>
              </div>
            )}
            {currentVariant?.is_tester && (
              <div className="flex justify-between p-3 bg-surface-alt rounded-lg">
                <dt className="text-muted">Tipo</dt>
                <dd className="font-medium text-ink">Tester</dd>
              </div>
            )}
          </dl>
        </section>

        {/* Related Products */}
        <RelatedProducts products={relatedProducts} />
      </Container>
    </article>
  );
}
                Consultar por WhatsApp
              </Button>
              <button
                onClick={() => setIsFavorite(!isFavorite)}
                className="p-4 rounded-xl border border-border hover:border-champagne hover:bg-champagne/5 transition-all"
                aria-label={isFavorite ? "Quitar de favoritos" : "Agregar a favoritos"}
                aria-pressed={isFavorite}
              >
                <Heart className={"h-6 w-6 transition-colors " + (isFavorite ? "fill-champagne text-champagne" : "text-muted")} aria-hidden="true" />
              </button>
            </div>

            {/* Benefits */}
            <div className="grid grid-cols-2 gap-3 pt-4 border-t border-border">
              <div className="flex items-center gap-3 p-3 bg-surface-alt rounded-xl">
                <Truck className="h-5 w-5 text-champagne" aria-hidden="true" />
                <div>
                  <p className="font-ui text-xs font-medium text-ink">Envío gratis</p>
                  <p className="font-ui text-xs text-muted">En compras > $1,500 MXN</p>
                </div>
              </div>
              <div className="flex items-center gap-3 p-3 bg-surface-alt rounded-xl">
                <Shield className="h-5 w-5 text-champagne" aria-hidden="true" />
                <div>
                  <p className="font-ui text-xs font-medium text-ink">Autenticidad garantizada</p>
                  <p className="font-ui text-xs text-muted">Productos 100% originales</p>
                </div>
              </div>
              <div className="flex items-center gap-3 p-3 bg-surface-alt rounded-xl">
                <RotateCcw className="h-5 w-5 text-champagne" aria-hidden="true" />
                <div>
                  <p className="font-ui text-xs font-medium text-ink">Devolución fácil</p>
                  <p className="font-ui text-xs text-muted">30 días sin complicaciones</p>
                </div>
              </div>
              <div className="flex items-center gap-3 p-3 bg-surface-alt rounded-xl">
                <MessageCircle className="h-5 w-5 text-champagne" aria-hidden="true" />
                <div>
                  <p className="font-ui text-xs font-medium text-ink">Asesoría experta</p>
                  <p className="font-ui text-xs text-muted">Por WhatsApp sin compromiso</p>
                </div>
              </div>
            </div>
          </div>
        </div>
          <div className="sticky top-24 lg:sticky lg:top-24">
            <ImageGallery
              images={displayImages}
              selectedIndex={selectedImageIndex}
              onSelect={setSelectedImageIndex}
            />
          </div>

          {/* Right: Product Info */}
          <div className="space-y-6">
      </div>
    </section>
  );
}