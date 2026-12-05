import { HTMLAttributes, forwardRef } from 'react';
import type { PriceBarData } from '../../types/admin';

export interface PriceBarChartProps extends HTMLAttributes<HTMLDivElement> {
  data: PriceBarData[];
  title?: string;
  height?: number;
}

export const PriceBarChart = forwardRef<HTMLDivElement, PriceBarChartProps>(
  ({ data, title = 'Top 10 Precios Máximos', height = 280, className = '', ...props }, ref) => {
    if (!data.length) {
      return (
        <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl p-6 ${className}`} {...props}>
          <h3 className="text-admin-text font-medium mb-4">{title}</h3>
          <p className="text-admin-text3 text-center py-8">Sin datos</p>
        </div>
      );
    }

    const maxPrice = Math.max(...data.map(d => d.price));
    const barHeight = 28;
    const gap = 8;
    const labelWidth = 140;
    const svgHeight = data.length * (barHeight + gap) + 20;

    return (
      <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl p-6 ${className}`} {...props}>
        <h3 className="text-admin-text font-medium mb-4">{title}</h3>
        <div className="overflow-x-auto">
          <svg
            width="100%"
            height={svgHeight}
            viewBox={`0 0 100% ${svgHeight}`}
            preserveAspectRatio="none"
            style={{ maxWidth: '100%' }}
            role="img"
            aria-label={`Gráfica de barras: ${title}`}
          >
            {/* Gradiente para las barras */}
            <defs>
              <linearGradient id="barGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="var(--color-admin-accent)" />
                <stop offset="100%" stopColor="var(--color-admin-accent2)" />
              </linearGradient>
            </defs>

            {data.map((item, i) => {
              const y = i * (barHeight + gap) + 10;
              const barWidthPercent = maxPrice > 0 ? (item.price / maxPrice) * 90 : 0;
              const priceMXN = (item.price / 100).toLocaleString('es-MX', { style: 'currency', currency: 'MXN', minimumFractionDigits: 0 });

              return (
                <g key={i}>
                  {/* Nombre del producto (truncado) */}
                  <text
                    x={5}
                    y={y + barHeight / 2 + 5}
                    className="text-admin-text text-sm font-ui truncate"
                    style={{ maxWidth: labelWidth }}
                    textAnchor="start"
                    dominantBaseline="middle"
                  >
                    {item.name}
                  </text>

                  {/* Barra de fondo */}
                  <rect
                    x={labelWidth}
                    y={y}
                    width="90%"
                    height={barHeight}
                    rx={4}
                    fill="var(--color-admin-surface2)"
                    className="border border-admin-border"
                  />

                  {/* Barra de valor con gradiente */}
                  <rect
                    x={labelWidth}
                    y={y}
                    width={`${barWidthPercent}%`}
                    height={barHeight}
                    rx={4}
                    fill="url(#barGradient)"
                  />

                  {/* Precio a la derecha */}
                  <text
                    x={`${labelWidth + 90}%`}
                    y={y + barHeight / 2 + 5}
                    className="text-admin-text2 text-sm font-mono tabular-nums"
                    textAnchor="end"
                    dominantBaseline="middle"
                  >
                    {priceMXN}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>
      </div>
    );
  }
);

PriceBarChart.displayName = 'PriceBarChart';