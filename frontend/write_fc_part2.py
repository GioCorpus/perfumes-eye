with open('src/components/products/FragranceCard.tsx', 'a', encoding='utf-8') as f:
    f.write("""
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
""")
print('Part 2 done')