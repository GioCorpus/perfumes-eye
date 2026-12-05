import { HTMLAttributes, forwardRef } from 'react';
import type { GenderDistribution } from '../../types/admin';

export interface GenderDonutProps extends HTMLAttributes<HTMLDivElement> {
  data: GenderDistribution[];
  title?: string;
  size?: number;
}

export const GenderDonut = forwardRef<HTMLDivElement, GenderDonutProps>(
  ({ data, title = 'Distribución por Género', size = 220, className = '', ...props }, ref) => {
    if (!data.length) {
      return (
        <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl p-6 ${className}`} {...props}>
          <h3 className="text-admin-text font-medium mb-4">{title}</h3>
          <p className="text-admin-text3 text-center py-8">Sin datos</p>
        </div>
      );
    }

    const total = data.reduce((sum, d) => sum + d.count, 0);
    const radius = size / 2 - 10;
    const strokeWidth = 24;
    const center = size / 2;

    // Calcular segmentos
    let currentAngle = -90; // empezar arriba
    const segments = data.map(item => {
      const percentage = total > 0 ? item.count / total : 0;
      const angle = percentage * 360;
      const startAngle = currentAngle;
      const endAngle = currentAngle + angle;
      currentAngle = endAngle;

      // Coordenadas para el path SVG
      const endRad = (endAngle * Math.PI) / 180;
      const x2 = center + radius * Math.cos(endRad);
      const y2 = center + radius * Math.sin(endRad);
      const largeArcFlag = angle > 180 ? 1 : 0;

      const pathD = `M ${center} ${center - radius} A ${radius} ${radius} 0 ${largeArcFlag} 1 ${x2} ${y2}`;

      return { ...item, percentage, startAngle, endAngle, pathD };
    });

    return (
      <div ref={ref} className={`bg-admin-surface border border-admin-border rounded-xl p-6 ${className}`} {...props}>
        <h3 className="text-admin-text font-medium mb-4">{title}</h3>
        <div className="flex flex-col md:flex-row items-center justify-center gap-8">
          {/* Donut SVG */}
          <div className="relative">
            <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} role="img" aria-label={title}>
              <defs>
                {segments.map((seg, i) => (
                  <linearGradient key={i} id={`grad-${seg.gender}`} x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor={seg.color} stopOpacity="0.9" />
                    <stop offset="100%" stopColor={seg.color} stopOpacity="0.6" />
                  </linearGradient>
                ))}
              </defs>

              {/* Círculo de fondo */}
              <circle
                cx={center}
                cy={center}
                r={radius}
                stroke="var(--color-admin-border)"
                strokeWidth={strokeWidth}
                fill="none"
              />

              {/* Segmentos */}
              {segments.map((seg, i) => (
                <path
                  key={i}
                  d={seg.pathD}
                  stroke={`url(#grad-${seg.gender})`}
                  strokeWidth={strokeWidth}
                  fill="none"
                  strokeLinecap="round"
                  filter="drop-shadow(0 2px 4px rgba(0,0,0,0.3))"
                />
              ))}

              {/* Centro con total */}
              <text
                x={center}
                y={center + 8}
                textAnchor="middle"
                dominantBaseline="middle"
                className="text-admin-text font-display text-2xl font-bold"
              >
                {total}
              </text>
              <text
                x={center}
                y={center + 28}
                textAnchor="middle"
                dominantBaseline="middle"
                className="text-admin-text3 text-xs font-ui"
              >
                Productos
              </text>
            </svg>
          </div>

          {/* Leyenda lateral */}
          <div className="flex flex-col gap-3 w-full md:w-auto min-w-[180px]">
            {segments.map(seg => (
              <div key={seg.gender} className="flex items-center gap-3">
                <div
                  className="w-4 h-4 rounded-full flex-shrink-0"
                  style={{ background: seg.color }}
                />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between">
                    <span className="text-admin-text text-sm font-medium truncate">
                      {seg.gender === 'MEN' ? 'Hombre' : seg.gender === 'WOMEN' ? 'Mujer' : 'Unisex'}
                    </span>
                    <span className="text-admin-text2 text-sm font-mono tabular-nums">
                      {seg.count}
                    </span>
                  </div>
                  <div className="h-1.5 bg-admin-surface2 rounded-full overflow-hidden mt-1">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${seg.percentage * 100}%`,
                        background: seg.color,
                      }}
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }
);

GenderDonut.displayName = 'GenderDonut';