import { ButtonHTMLAttributes, forwardRef } from 'react';

export type ButtonVariant = 'primary' | 'outline' | 'champagne' | 'ghost' | 'whatsapp';
export type ButtonSize = 'sm' | 'md' | 'lg';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  isLoading?: boolean;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
}

// Theme-aware variant styles using CSS variables ONLY (no dark: classes)
// Light mode uses --color-ink (dark), --color-surface (white), --color-champagne (gold)
// Dark mode uses --color-ink (light), --color-surface (dark), --color-champagne (gold)
// CSS variables automatically swap based on .dark class on <html>
const variantStyles: Record<ButtonVariant, string> = {
  // Primary: Dark background (ink) with white text in light mode; Light background (ink=light) with dark text in dark mode
  primary: 'bg-[var(--color-ink)] text-white hover:bg-[var(--color-ink)]/90 border border-[var(--color-ink)]',
  // Outline: Transparent background with ink border/text; hover fills with ink
  outline: 'bg-transparent text-[var(--color-ink)] border border-[var(--color-ink)] hover:bg-[var(--color-ink)] hover:text-white',
  // Champagne: Gold background with ink text (works in both modes since champagne is gold in both)
  champagne: 'bg-[var(--color-champagne)] text-[var(--color-ink)] hover:bg-[var(--color-champagne-hover)] border border-[var(--color-champagne)]',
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