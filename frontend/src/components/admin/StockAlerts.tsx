import { HTMLAttributes, forwardRef } from 'react';
import type { StockAlertItem } from '../../types/admin';

export interface StockAlertsProps extends HTMLAttributes<HTMLDivElement> {
  items: StockAlertItem[];
  title?: string;
  maxItems?: number;
}

export const StockAlerts = forwardRef<HTMLDivElement, StockAlertsProps>(
  ({ items, title = 'Semáforo de Stock', maxItems = 15, className = '', ...props }, ref) => {
    const displayItems = items.slice(0, maxItems);

    if (!displayItems.length) {
      return (
        <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl ${className}`} {...props}>
          <div className="p-6 text-center text-admin-text3">Sin datos de stock</div>
        </div>
      );
    }

    return (
      <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl overflow-hidden ${className}`} {...props}>
        <div className="px-5 py-4 border-b border-admin-border">
          <h3 className="text-admin-text font-medium flex items-center gap-2">
            {title}
            <span className="text-admin-text2 text-sm font-normal">(ordenados asc)</span>
          </h3>
        </div>
        <div className="divide-y divide-admin-border">
          {displayItems.map((item, index) => (
            <div
              key={index}
              className="px-5 py-3 flex items-center gap-4 hover:bg-admin-surface2/50 transition-colors"
            >
              <span className="text-admin-text3 text-sm font-mono w-6 text-right">{index + 1}.</span>
              <div className="flex-1 min-w-0">
                <p className="text-admin-text text-sm font-medium truncate">{item.productName}</p>
                <p className="text-admin-text3 text-xs truncate">{item.brandName} • {item.variantName}</p>
              </div>
              <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-mono font-medium ${item.isLow ? 'bg-admin-red/20 text-admin-red' : 'bg-admin-green/20 text-admin-green'}`}>
                {item.stock} uds
              </span>
            </div>
          ))}
        </div>
        {items.length > maxItems && (
          <div className="px-5 py-3 border-t border-admin-border text-center">
            <span className="text-admin-text2 text-sm">Mostrando {maxItems} de {items.length} variantes</span>
          </div>
        )}
      </div>
    );
  }
);

StockAlerts.displayName = 'StockAlerts';