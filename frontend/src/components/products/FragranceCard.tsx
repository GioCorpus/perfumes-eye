import { Heart, ShoppingBag, Star } from 'lucide-react';  
import { Badge } from '../ui';  
import { useRef } from 'react'; 

export interface FragranceCardProps {
  name: string;
  brand: string;
  price: number;
  originalPrice?: number;
  image?: string;
  rating?: number;
  reviewCount?: number;
  inventoryType?: 'own_stock' | 'supplier_stock' | 'made_to_order';
  isFavorite?: boolean;
  onFavoriteToggle?: () => void;
  onAddToCart?: () => void;
  onClick?: () => void;
}

const INVENTORY_LABELS: Record<string, { label: string; variant: 'default' | 'champagne' | 'muted' | 'success' | 'outline' }> = {
  own_stock: { label: 'Stock propio', variant: 'success' },
  supplier_stock: { label: 'Stock proveedor', variant: 'champagne' },
  made_to_order: { label: 'Bajo pedido', variant: 'outline' },
};

function formatMXN(amount: number): string {
  return new Intl.NumberFormat('es-MX', {
    style: 'currency',
    currency: 'MXN',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount);
}

export function FragranceCard({
  name,
  brand,
  price,
  originalPrice,
  image,
  rating = 4.5,
  reviewCount = 0,
  inventoryType = 'own_stock',
  isFavorite = false,
  onFavoriteToggle,
  onAddToCart,
  onClick,
}: FragranceCardProps) {
  const inventory = INVENTORY_LABELS[inventoryType] || INVENTORY_LABELS.own_stock;
  const placeholderRef = useRef<HTMLDivElement>(null);

  const handleImageError = (e: React.SyntheticEvent<HTMLImageElement>) => {
    const target = e.currentTarget;
    target.style.display = 'none';
    if (placeholderRef.current) {
      placeholderRef.current.style.display = 'flex';
    }
  };

  return (
    <article
      className="group relative bg-[var(--color-surface)] border border-[var(--color-border)] rounded-xl overflow-hidden transition-all duration-300 hover:shadow-lg hover:border-[var(--color-champagne)]/50 cursor-pointer"
      onClick={onClick}
      onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onClick?.(); } }}
      tabIndex={0}
      role="button"
      aria-label={name}
    >
      {/* Image */}
      <div className="relative aspect-square bg-[var(--color-surface-alt)] overflow-hidden">
        {image ? (
          <img
            src={image}
            alt={`${brand} ${name} 100 ml`}
            className="w-full h-full object-contain transition-transform duration-500 group-hover:scale-105"
            loading="lazy"
            onError={handleImageError}
          />
        ) : (
          <div
            ref={placeholderRef}
            className="w-full h-full flex flex-col items-center justify-center gap-2 p-4 text-center bg-[var(--color-surface-alt)]"
          >
            {/* Minimal 100ml perfume bottle silhouette */}
            <svg
              className="w-20 h-28 text-[var(--color-muted)]/40"
              viewBox="0 0 60 84"
              fill="none"
              aria-hidden="true"
            >
              {/* Bottle body */}
              <path
                d="M22 8 L20 72 C20 76 24 78 28 78 H32 C36 78 40 76 40 72 L38 8 Z"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              {/* Bottle neck */}
              <path
                d="M26 8 L25 4 C25 2 27 0 30 0 C33 0 35 2 35 4 L34 8"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              {/* Cap */}
              <rect x="24" y="0" width="12" height="4" rx="1" stroke="currentColor" strokeWidth="2" />
              {/* 100ml label */}
              <text
                x="30"
                y="58"
                textAnchor="middle"
                fontSize="8"
                fill="currentColor"
                fontFamily="system-ui, sans-serif"
                fontWeight="500"
              >
                100 ml
              </text>
            </svg>
            <span className="text-sm font-medium text-[var(--color-muted)] line-clamp-2 max-w-[80%]">{name}</span>
            <span className="text-xs text-[var(--color-muted)]/60">{brand}</span>
          </div>
        )}

        {/* Placeholder (hidden by default, shown on image error) */}
        <div
          ref={placeholderRef}
          style={{ display: 'none' }}
          className="w-full h-full flex flex-col items-center justify-center gap-2 p-4 text-center bg-[var(--color-surface-alt)]"
        >
          {/* Minimal 100ml perfume bottle silhouette */}
          <svg
            className="w-20 h-28 text-[var(--color-muted)]/40"
            viewBox="0 0 60 84"
            fill="none"
            aria-hidden="true"
          >
            <path
              d="M22 8 L20 72 C20 76 24 78 28 78 H32 C36 78 40 76 40 72 L38 8 Z"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <path
              d="M26 8 L25 4 C25 2 27 0 30 0 C33 0 35 2 35 4 L34 8"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <rect x="24" y="0" width="12" height="4" rx="1" stroke="currentColor" strokeWidth="2" />
            <text
              x="30"
              y="58"
              textAnchor="middle"
              fontSize="8"
              fill="currentColor"
              fontFamily="system-ui, sans-serif"
              fontWeight="500"
            >
              100 ml
            </text>
          </svg>
          <span className="text-sm font-medium text-[var(--color-muted)] line-clamp-2 max-w-[80%]">{name}</span>
          <span className="text-xs text-[var(--color-muted)]/60">{brand}</span>
        </div>

        {/* Favorite Button */}
        <button
          type="button"
          className="absolute top-3 right-3 z-10 p-2 rounded-full bg-[var(--color-surface)]/90 backdrop-blur-sm shadow-sm hover:bg-[var(--color-surface)] transition-all duration-200"
          onClick={(e) => { e.stopPropagation(); onFavoriteToggle?.(); }}
          aria-label={isFavorite ? 'Quitar de favoritos' : 'Agregar a favoritos'}
          aria-pressed={isFavorite}
        >
          <Heart
            className={`h-5 w-5 transition-colors ${isFavorite ? 'fill-[var(--color-champagne)] text-[var(--color-champagne)]' : 'text-[var(--color-muted)]'}`}
            aria-hidden="true"
          />
        </button>

        {/* Inventory Badge */}
        <div className="absolute bottom-3 left-3">
          <Badge variant={inventory.variant} size="sm">
            {inventory.label}
          </Badge>
        </div>

        {/* Quick Add to Cart */}
        {onAddToCart && (
          <button
            type="button"
            className="absolute bottom-3 right-3 p-2 rounded-full bg-[var(--color-surface)]/90 backdrop-blur-sm shadow-sm opacity-0 group-hover:opacity-100 translate-y-2 group-hover:translate-y-0 transition-all duration-200 hover:bg-[var(--color-champagne)] hover:text-[var(--color-ink)]"
            onClick={(e) => { e.stopPropagation(); onAddToCart(); }}
            aria-label="Agregar al carrito"
          >
            <ShoppingBag className="h-5 w-5" aria-hidden="true" />
          </button>
        )}
      </div>

      {/* Content */}
      <div className="p-4 space-y-2">
        <div className="flex items-start justify-between gap-2">
          <div>
            <p className="font-ui text-xs font-medium text-[var(--color-champagne)] tracking-wide uppercase">{brand}</p>
            <h3 className="font-display text-lg font-medium text-[var(--color-ink)] mt-0.5 line-clamp-1">{name}</h3>
          </div>
        </div>

        {/* Rating */}
        {rating && (
          <div className="flex items-center gap-1.5">
            <div className="flex items-center gap-0.5" aria-label={`${rating} de 5 estrellas`}>
              <Star className="h-4 w-4 fill-[var(--color-champagne)] text-[var(--color-champagne)]" aria-hidden="true" />
              <span className="font-ui text-sm font-medium text-[var(--color-ink)]">{rating.toFixed(1)}</span>
            </div>
            {reviewCount > 0 && (
              <span className="font-ui text-xs text-[var(--color-muted)]">({reviewCount})</span>
            )}
          </div>
        )}

        {/* Price */}
        <div className="flex items-baseline gap-2">
          <span className="font-ui text-xl font-semibold text-[var(--color-ink)] tabular-nums">{formatMXN(price)}</span>
          {originalPrice && originalPrice > price && (
            <span className="font-ui text-sm text-[var(--color-muted)] line-through">{formatMXN(originalPrice)}</span>
          )}
        </div>
      </div>
    </article>
  );
}
