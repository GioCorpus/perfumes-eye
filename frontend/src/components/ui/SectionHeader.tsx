import { HTMLAttributes, forwardRef } from 'react';

export interface SectionHeaderProps extends HTMLAttributes<HTMLDivElement> {
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
  align?: 'left' | 'center';
}

export const SectionHeader = forwardRef<HTMLDivElement, SectionHeaderProps>(
  ({ title, subtitle, action, align = 'left', className = '', ...props }, ref) => {
    const alignClasses = align === 'center' ? 'text-center' : 'text-left';
    const flexDirection = align === 'center' ? 'items-center' : 'items-start';

    return (
      <div
        ref={ref}
        className={`flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4 ${alignClasses} ${flexDirection} ${className}`}
        {...props}
      >
        <div>
          <h2 className="font-display text-2xl sm:text-3xl font-medium text-ink tracking-tight text-balance">
            {title}
          </h2>
          {subtitle && (
            <p className="mt-1 text-muted text-base sm:text-lg font-ui">
              {subtitle}
            </p>
          )}
        </div>
        {action && (
          <div className="w-full sm:w-auto mt-4 sm:mt-0 flex justify-center sm:justify-end">
            {action}
          </div>
        )}
      </div>
    );
  }
);

SectionHeader.displayName = 'SectionHeader';