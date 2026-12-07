import { ButtonHTMLAttributes, forwardRef } from 'react';

export type ButtonVariant = 'primary' | 'secondary' | 'outline' | 'champagne' | 'ghost' | 'whatsapp';
export type ButtonSize = 'sm' | 'md' | 'lg';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  isLoading?: boolean;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
}

// Theme-aware variant styles using CSS variables ONLY (no dark: classes)
// CSS variables automatically swap based on [data-theme="dark"] or .dark on <html>
// Key principle: Primary CTA always has high contrast - dark bg + light text OR accent bg + dark text
const variantStyles: Record<ButtonVariant, string> = {
  // Primary: Luxury champagne accent background with ALWAYS dark text (ink)
  // Works in both modes because --color-btn-primary-text is always dark (#151515)
  primary: 'bg-[var(--color-champagne)] text-[var(--color-btn-primary-text)] hover:bg-[var(--color-champagne-hover)] border border-[var(--color-champagne)]',
  // Secondary (formerly primary-dark): Deep ink background with light text
  // Light: --color-ink (#151515) bg + white text | Dark: --color-surface-elevated (#1E222C) bg + --color-ink (light) text
  secondary: 'bg-[var(--color-btn-secondary-bg)] text-[var(--color-btn-secondary-text)] hover:bg-[var(--color-btn-secondary-bg)]/90 border border-[var(--color-btn-secondary-bg)]',
  // Outline: Transparent with ink border/text; hover fills with ink (light mode) or surface-elevated (dark mode)
  // Uses --color-btn-outline-hover-bg and --color-btn-outline-hover-text which swap per mode
  outline: 'bg-transparent text-[var(--color-ink)] border border-[var(--color-ink)] hover:bg-[var(--color-btn-outline-hover-bg)] hover:text-[var(--color-btn-outline-hover-text)]',
  // Champagne: Gold background with ink text (alias for primary, kept for compatibility)
  champagne: 'bg-[var(--color-champagne)] text-[var(--color-btn-primary-text)] hover:bg-[var(--color-champagne-hover)] border border-[var(--color-champagne)]',
  // Ghost: Transparent with ink text; hover uses surface-alt
  ghost: 'bg-transparent text-[var(--color-ink)] hover:bg-[var(--color-surface-alt)] border border-transparent',
  // WhatsApp: Green brand colors (consistent across themes)
  whatsapp: 'bg-green-600 text-white hover:bg-green-700 border border-green-600',
};

const sizeStyles: Record<ButtonSize, string> = {
  sm: 'px-3 py-1.5 text-sm gap-1.5',
  md: 'px-5 py-2.5 text-base gap-2',
  lg: 'px-7 py-3 text-lg gap-2.5',
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      children,
      variant = 'primary',
      size = 'md',
      isLoading = false,
      disabled,
      className = '',
      leftIcon,
      rightIcon,
      ...props
    },
    ref
  ) => {
    const isDisabled = disabled || isLoading;

    return (
      <button
        ref={ref}
        type="button"
        disabled={isDisabled}
        aria-busy={isLoading}
        aria-disabled={isDisabled}
        className={`
          inline-flex items-center justify-center font-medium rounded-md
          transition-all duration-200 ease-out
          focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-champagne focus-visible:ring-offset-2
          disabled:opacity-50 disabled:cursor-not-allowed
          ${variantStyles[variant]} ${sizeStyles[size]} ${className}
        `}
        {...props}
      >
        {isLoading ? (
          <svg
            className="animate-spin h-4 w-4"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
          </svg>
        ) : (
          <>
            {leftIcon && <span className="flex-shrink-0" aria-hidden="true">{leftIcon}</span>}
            {children}
            {rightIcon && <span className="flex-shrink-0" aria-hidden="true">{rightIcon}</span>}
          </>
        )}
      </button>
    );
  }
);

Button.displayName = 'Button';