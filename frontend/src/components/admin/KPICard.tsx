import { HTMLAttributes, forwardRef } from 'react';

type BorderColor = 'accent' | 'green' | 'red' | 'blue' | 'purple' | 'gold';

export interface KPICardProps extends HTMLAttributes<HTMLDivElement> {
  /** Icono (emoji o componente) */
  icon: React.ReactNode;
  /** Valor principal (string o número) */
  value: string | number;
  /** Etiqueta descriptiva */
  label: string;
  /** Subtexto opcional */
  sub?: string;
  /** Color del borde superior */
  borderColor?: BorderColor;
}

const borderColorMap: Record<BorderColor, string> = {
  accent: 'border-admin-accent',
  green: 'border-admin-green',
  red: 'border-admin-red',
  blue: 'border-admin-blue',
  purple: 'border-admin-purple',
  gold: 'border-admin-gold',
};

export const KPICard = forwardRef<HTMLDivElement, KPICardProps>(
  ({ icon, value, label, sub, borderColor = 'accent', className = '', ...props }, ref) => {
    return (
      <div
        ref={ref}
        className={`relative bg-admin-surface border border-admin-border rounded-xl p-5 sm:p-6 transition-all hover:border-admin-accent/50 ${borderColorMap[borderColor]} border-t-4 ${className}`}
        {...props}
      >
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <p className="text-admin-text2 text-sm font-medium tracking-wide uppercase">{label}</p>
            <p className="mt-1 text-admin-text text-2xl sm:text-3xl font-bold font-display tabular-nums">
              {value}
            </p>
            {sub && (
              <p className="mt-1 text-admin-text3 text-xs font-ui">{sub}</p>
            )}
          </div>
          <div className="flex-shrink-0 w-12 h-12 rounded-lg bg-admin-surface2 flex items-center justify-center text-2xl">
            {icon}
          </div>
        </div>
      </div>
    );
  }
);

KPICard.displayName = 'KPICard';