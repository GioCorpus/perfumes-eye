import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Menu, X, Sparkles, ShoppingBag } from 'lucide-react';
import { Container } from '../ui';
import { ThemeToggle } from '../ui/ThemeToggle';

interface NavLink {
  path: string;
  label: string;
}

const NAV_LINKS: NavLink[] = [
  { path: '/', label: 'Inicio' },
  { path: '/catalogo', label: 'Catálogo' },
  { path: '/nosotros', label: 'Nosotros' },
  { path: '/contacto', label: 'Contacto' },
];

export function Header() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const location = useLocation();

  const toggleMenu = () => setIsMenuOpen((prev) => !prev);
  const closeMenu = () => setIsMenuOpen(false);

  return (
    <header className="sticky top-0 z-50 bg-white/95 dark:bg-gray-950/95 backdrop-blur-sm border-b border-border dark:border-gray-800">
      <nav className="relative" aria-label="Navegación principal">
        <Container as="div">
          <div className="flex h-16 sm:h-20 items-center justify-between">
            {/* Brand */}
            <Link
              to="/"
              className="flex items-center gap-2 font-display text-xl sm:text-2xl font-medium text-ink dark:text-white"
              aria-label="Perfumes EYE - Inicio"
              onClick={closeMenu}
            >
              <Sparkles className="h-7 w-7 text-champagne" aria-hidden="true" />
              <span className="tracking-tight">PERFUMES EYE</span>
            </Link>

            {/* Desktop Navigation */}
            <div className="hidden md:flex md:items-center md:gap-8">
              {NAV_LINKS.map((link) => (
                <Link
                  key={link.path}
                  to={link.path}
                  className={`
                    text-sm font-medium transition-colors duration-200
                    ${location.pathname === link.path
                      ? 'text-champagne'
                      : 'text-ink dark:text-white hover:text-champagne dark:hover:text-champagne'
                    }
                  `}
                  aria-current={location.pathname === link.path ? 'page' : undefined}
                  onClick={closeMenu}
                >
                  {link.label}
                </Link>
              ))}

              <Link to="/carrito" onClick={closeMenu} aria-label="Carrito de compras">
                <ShoppingBag className="h-5 w-5 text-ink dark:text-white hover:text-champagne dark:hover:text-champagne transition-colors" aria-hidden="true" />
              </Link>

              <ThemeToggle />
            </div>

            {/* Mobile Menu Button */}
            <div className="md:hidden flex items-center gap-4">
              <Link to="/carrito" aria-label="Carrito de compras">
                <ShoppingBag className="h-5 w-5 text-ink dark:text-white" aria-hidden="true" />
              </Link>
              <button
                type="button"
                className="inline-flex items-center justify-center p-2 rounded-md text-ink dark:text-white hover:bg-surface-alt dark:hover:bg-gray-800"
                onClick={toggleMenu}
                aria-expanded={isMenuOpen}
                aria-controls="mobile-menu"
                aria-label={isMenuOpen ? 'Cerrar menú' : 'Abrir menú'}
              >
                {isMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
              </button>
            </div>
          </div>

          {/* Mobile Menu */}
          {isMenuOpen && (
            <div
              id="mobile-menu"
              className="md:hidden py-4 border-t border-border dark:border-gray-700 animate-slide-down"
              role="navigation"
              aria-label="Menú móvil"
            >
              <div className="flex flex-col gap-2">
                {NAV_LINKS.map((link) => (
                  <Link
                    key={link.path}
                    to={link.path}
                    className={`
                      px-2 py-3 text-base font-medium rounded-md
                      ${location.pathname === link.path
                        ? 'bg-surface-alt dark:bg-gray-800 text-champagne'
                        : 'text-ink dark:text-white hover:bg-surface-alt dark:hover:bg-gray-800 hover:text-champagne dark:hover:text-champagne'
                      }
                    `}
                    aria-current={location.pathname === link.path ? 'page' : undefined}
                    onClick={closeMenu}
                  >
                    {link.label}
                  </Link>
                ))}
                <div className="pt-2 border-t border-border dark:border-gray-700 flex items-center justify-between">
                  <Link
                    to="/carrito"
                    className="text-base font-medium text-ink dark:text-white hover:text-champagne dark:hover:text-champagne"
                    onClick={closeMenu}
                  >
                    Carrito
                  </Link>
                  <ShoppingBag className="h-5 w-5 text-ink dark:text-white" aria-hidden="true" />
                </div>
                <div className="pt-2 flex justify-center">
                  <ThemeToggle />
                </div>
              </div>
            </div>
          )}
        </Container>
      </nav>
    </header>
  );
}