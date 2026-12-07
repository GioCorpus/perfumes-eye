import { Sun, Moon } from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';

export function ThemeToggle() {
  const { theme, toggle } = useTheme();
  const isDark = theme === 'dark';

  return (
    <button
      onClick={toggle}
      aria-label={isDark ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}
      aria-pressed={isDark}
      className={`
        relative inline-flex items-center justify-center
        w-10 h-10 rounded-full border
        transition-all duration-300 ease-in-out
        focus-visible:outline-none focus-visible:ring-2
        focus-visible:ring-champagne focus-visible:ring-offset-2
        focus-visible:ring-offset-[var(--color-surface)]
        ${isDark
          ? 'bg-[var(--color-surface-alt)] border-[var(--color-border)] text-[var(--color-champagne)] hover:bg-[var(--color-border)]'
          : 'bg-[var(--color-surface-alt)] border-[var(--color-border)] text-[var(--color-ink)] hover:bg-[var(--color-border)]'
        }
      `}
      type="button"
    >
      <span className="sr-only">
        {isDark ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}
      </span>
      {isDark ? (
        <Sun className="h-5 w-5 transition-transform duration-300 rotate-0" aria-hidden="true" />
      ) : (
        <Moon className="h-5 w-5 transition-transform duration-300 rotate-0" aria-hidden="true" />
      )}
    </button>
  );
}