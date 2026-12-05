import { HTMLAttributes, forwardRef } from 'react';
import { Badge } from '../ui';
import type { BrandItem } from '../../types/admin';

export interface BrandTableProps extends HTMLAttributes<HTMLDivElement> {
  brands: BrandItem[];
  title?: string;
}

const ORIGIN_CONFIG: Record<BrandItem['origin_type'], { label: string; color: string; bg: string; border: string }> = {
  ARABIAN: { label: 'Árabe', color: 'text-admin-purple', bg: 'bg-admin-purple/15', border: 'border-admin-purple/30' },
  DESIGNER: { label: 'Diseñador', color: 'text-admin-gold', bg: 'bg-admin-gold/15', border: 'border-admin-gold/30' },
};

export const BrandTable = forwardRef<HTMLDivElement, BrandTableProps>(
  ({ brands, title = 'Marcas', className = '', ...props }, ref) => {
    if (!brands.length) {
      return (
        <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl ${className}`} {...props}>
          <div className="p-6 text-center text-admin-text3">Sin marcas</div>
        </div>
      );
    }

    return (
      <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl overflow-hidden ${className}`} {...props}>
        <div className="px-5 py-4 border-b border-admin-border">
          <h3 className="text-admin-text font-medium">{title} <span className="text-admin-text2 font-normal">({brands.length})</span></h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm" role="table">
            <thead>
              <tr className="bg-admin-surface2 text-admin-text3 font-medium text-left">
                <th className="px-5 py-3 font-ui">Nombre</th>
                <th className="px-5 py-3 font-ui hidden sm:table-cell">Slug</th>
                <th className="px-5 py-3 font-ui">Tipo</th>
                <th className="px-5 py-3 font-ui text-center">Activa</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-admin-border">
              {brands.map(brand => {
                const originCfg = ORIGIN_CONFIG[brand.origin_type];
                return (
                  <tr key={brand.id} className="hover:bg-admin-surface2/50 transition-colors">
                    <td className="px-5 py-3 font-ui text-admin-text">{brand.name}</td>
                    <td className="px-5 py-3 text-admin-text2 font-mono hidden sm:table-cell">{brand.slug}</td>
                    <td className="px-5 py-3">
                      <Badge
                        variant="outline"
                        className={`${originCfg.bg} ${originCfg.color} ${originCfg.border}`}
                      >
                        {originCfg.label}
                      </Badge>
                    </td>
                    <td className="px-5 py-3 text-center">
                      <span className={brand.is_active ? 'text-admin-green' : 'text-admin-red'}>
                        {brand.is_active ? '✓' : '✗'}
                      </span>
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

BrandTable.displayName = 'BrandTable';