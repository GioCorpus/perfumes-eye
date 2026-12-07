import { HTMLAttributes, forwardRef } from 'react';

export type BadgeVariant = 'default' | 'champagne' | 'muted' | 'success' | 'outline';
export type BadgeSize = 'sm' | 'md';

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
  size?: BadgeSize;
}

// Theme-aware variant styles using CSS variables ONLY (no dark: classes)
// Light mode uses --color-ink (dark), --color-surface (white), --color-champagne (gold)
// Dark mode uses --color-ink (light), --color-surface (dark), --color-champagne (gold)
// CSS variables automatically swap based on .dark class on <html>
const variantStyles: Record<BadgeVariant, string> = {
  default: 'bg-[var(--color-ink)] text-white',
  champagne: 'bg-[var(--color-champagne)] text-[var(--color-ink)]',
  muted: 'bg-[var(--color-surface-alt)] text-[var(--color-muted)]',
  success: 'bg-[var(--color-success)] text-white',
  outline: 'bg-transparent text-[var(--color-ink)] border border-[var(--color-ink)]',
};

const sizeStyles: Record<BadgeSize, string> = {
  sm: 'px-2 py-0.5 text-xs',
  md: 'px-2.5 py-1 text-sm',
};

export const Badge = forwardRef<HTMLSpanElement, BadgeProps>(
  ({ children, variant = 'default', size = 'md', className = '', ...props }, ref) => {
    return (
      <span
        ref={ref}
        className={`
          inline-flex items-center font-medium rounded-full
          ${variantStyles[variant]} ${sizeStyles[size]} ${className}
        `}
        {...props}
      >
        {children}
      </span>
    );
  }
);

Badge.displayName = 'Badge';