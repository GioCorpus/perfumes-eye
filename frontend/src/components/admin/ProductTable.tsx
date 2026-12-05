import { HTMLAttributes, forwardRef } from 'react';
import { Badge } from '../ui';
import type { ProductItem } from '../../types/admin';

export interface ProductTableProps extends HTMLAttributes<HTMLDivElement> {
  products: ProductItem[];
  title?: string;
}

const GENDER_CONFIG: Record<ProductItem['gender'], { label: string; color: string; bg: string }> = {
  MEN: { label: 'Hombre', color: 'text-admin-blue', bg: 'bg-admin-blue/15' },
  WOMEN: { label: 'Mujer', color: 'text-admin-red', bg: 'bg-admin-red/15' },
  UNISEX: { label: 'Unisex', color: 'text-admin-green', bg: 'bg-admin-green/15' },
};

export const ProductTable = forwardRef<HTMLDivElement, ProductTableProps>(
  ({ products, title = 'Productos', className = '', ...props }, ref) => {
    if (!products.length) {
      return (
        <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl ${className}`} {...props}>
          <div className="p-6 text-center text-admin-text3">Sin productos</div>
        </div>
      );
    }

    return (
      <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl overflow-hidden ${className}`} {...props}>
        <div className="px-5 py-4 border-b border-admin-border">
          <h3 className="text-admin-text font-medium">{title} <span className="text-admin-text2 font-normal">({products.length})</span></h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm" role="table">
            <thead>
              <tr className="bg-admin-surface2 text-admin-text3 font-medium text-left">
                <th className="px-5 py-3 font-ui">Nombre</th>
                <th className="px-5 py-3 font-ui hidden sm:table-cell">Marca</th>
                <th className="px-5 py-3 font-ui hidden md:table-cell">Género</th>
                <th className="px-5 py-3 font-ui text-right hidden lg:table-cell">Precio (MXN)</th>
                <th className="px-5 py-3 font-ui">Tags</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-admin-border">
              {products.map(product => {
                const genderCfg = GENDER_CONFIG[product.gender];
                const priceMXN = (product.max_price_mxn / 100).toLocaleString('es-MX', {
                  style: 'currency',
                  currency: 'MXN',
                  minimumFractionDigits: 0,
                });

                return (
                  <tr key={product.id} className="hover:bg-admin-surface2/50 transition-colors">
                    <td className="px-5 py-3 font-ui text-admin-text truncate max-w-[200px]">
                      {product.name}
                    </td>
                    <td className="px-5 py-3 text-admin-text2 hidden sm:table-cell truncate max-w-[120px]">
                      {product.brand_name}
                    </td>
                    <td className="px-5 py-3 hidden md:table-cell">
                      <Badge variant="outline" className={`${genderCfg.bg} ${genderCfg.color} border-current`}>
                        {genderCfg.label}
                      </Badge>
                    </td>
                    <td className="px-5 py-3 text-admin-text font-mono tabular-nums text-right hidden lg:table-cell">
                      {priceMXN}
                    </td>
                    <td className="px-5 py-3">
                      <div className="flex flex-wrap gap-1.5">
                        {product.is_featured && (
                          <Badge variant="champagne" size="sm">★ Destacado</Badge>
                        )}
                        {product.is_new_arrival && (
                          <Badge variant="outline" size="sm" className="border-admin-green text-admin-green">NEW</Badge>
                        )}
                        {!product.is_active && (
                          <Badge variant="muted" size="sm">Inactivo</Badge>
                        )}
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    );
  }
);

ProductTable.displayName = 'ProductTable';