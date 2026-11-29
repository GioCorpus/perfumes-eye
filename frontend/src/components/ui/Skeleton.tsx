import { HTMLAttributes, forwardRef } from 'react';

export type SkeletonVariant = 'text' | 'circular' | 'rectangular' | 'card';

export interface SkeletonProps extends HTMLAttributes<HTMLDivElement> {
  variant?: SkeletonVariant;
  width?: string | number;
  height?: string | number;
  lines?: number;
}

const baseStyle = 'bg-surface-alt animate-pulse rounded';

export const Skeleton = forwardRef<HTMLDivElement, SkeletonProps>(
  ({ variant = 'rectangular', width, height, lines = 1, className = '', ...props }, ref) => {
    if (variant === 'text') {
      return (
        <div ref={ref} className={`flex flex-col gap-2 ${className}`} {...props}>
          {Array.from({ length: lines }).map((_, i) => (
            <div
              key={i}
              className={baseStyle}
              style={{
                width: typeof width === 'number' ? `${width}px` : width || (i === lines - 1 ? '60%' : '100%'),
                height: typeof height === 'number' ? `${height}px` : height || '1rem',
              }}
            />
          ))}
        </div>
      );
    }

    if (variant === 'circular') {
      return (
        <div
          ref={ref}
          className={`${baseStyle} rounded-full ${className}`}
          style={{
            width: typeof width === 'number' ? `${width}px` : width || '3rem',
            height: typeof height === 'number' ? `${height}px` : height || '3rem',
          }}
          {...props}
        />
      );
    }

    if (variant === 'card') {
      return (
        <div
          ref={ref}
          className={`${className}`}
          {...props}
        >
          <div className={`${baseStyle} rounded-lg mb-3`} style={{ height: '160px', width: '100%' }} />
          <div className={`${baseStyle} h-6 w-3/4 mb-2`} />
          <div className={`${baseStyle} h-4 w-1/2 mb-2`} />
          <div className={`${baseStyle} h-4 w-1/3`} />
        </div>
      );
    }

    return (
      <div
        ref={ref}
        className={`${baseStyle} ${className}`}
        style={{
          width: typeof width === 'number' ? `${width}px` : width || '100%',
          height: typeof height === 'number' ? `${height}px` : height || '1rem',
        }}
        {...props}
      />
    );
  }
);

Skeleton.displayName = 'Skeleton';