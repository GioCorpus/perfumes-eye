import { Link } from 'react-router-dom';
import { Sparkles, MapPin, Truck, Shield, Heart, Facebook, Instagram, Twitter, Youtube } from 'lucide-react';
import { Container } from '../ui';

const FOOTER_LINKS = {
  empresa: [
    { label: 'Sobre nosotros', path: '/nosotros' },
    { label: 'Nuestra historia', path: '/nosotros#historia' },
    { label: 'Sostenibilidad', path: '/sostenibilidad' },
    { label: 'Prensa', path: '/prensa' },
  ],
  cliente: [
    { label: 'Envíos y devoluciones', path: '/envios' },
    { label: 'Guía de tallas', path: '/guia-tallas' },
    { label: 'Preguntas frecuentes', path: '/faq' },
    { label: 'Contacto', path: '/contacto' },
  ],
  legal: [
    { label: 'Términos y condiciones', path: '/terminos' },
    { label: 'Política de privacidad', path: '/privacidad' },
    { label: 'Política de cookies', path: '/cookies' },
    { label: 'Aviso legal', path: '/aviso-legal' },
  ],
};

const SOCIAL_LINKS = [
  { icon: Instagram, label: 'Instagram', href: 'https://instagram.com/perfumeseye' },
  { icon: Facebook, label: 'Facebook', href: 'https://facebook.com/perfumeseye' },
  { icon: Twitter, label: 'Twitter', href: 'https://twitter.com/perfumeseye' },
  { icon: Youtube, label: 'YouTube', href: 'https://youtube.com/perfumeseye' },
];

export function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="bg-[var(--color-surface-alt)] border-t border-[var(--color-border)]" role="contentinfo">
      <Container as="section" className="py-12 lg:py-16">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-8 lg:gap-12">
          <div className="lg:col-span-2">
            <Link to="/" className="flex items-center gap-2 font-display text-xl lg:text-2xl font-medium text-[var(--color-ink)] mb-6" aria-label="Perfumes EYE - Inicio">
              <Sparkles className="h-7 w-7 text-[var(--color-champagne)]" aria-hidden="true" />
              <span className="tracking-tight">PERFUMES EYE</span>
            </Link>
            <p className="text-[var(--color-text-muted)] text-sm lg:text-base max-w-xs mb-6 leading-relaxed">
              El arte de la fragancia. Perfumes árabes auténticos y de diseñador para México.
              Calidad verificada, envíos nacionales y experiencia luxury.
            </p>
            <div className="flex items-center gap-3 text-[var(--color-text-muted)] text-sm">
              <span className="flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5" aria-hidden="true" />
                México
              </span>
              <span className="flex items-center gap-1">
                <span className="font-mono text-[var(--color-champagne)]">MXN</span>
              </span>
            </div>
          </div>

          <nav aria-label="Empresa">
            <h3 className="font-ui font-semibold text-[var(--color-ink)] mb-4">Empresa</h3>
            <ul className="space-y-2">
              {FOOTER_LINKS.empresa.map((link) => (
                <li key={link.path}>
                  <Link to={link.path} className="text-[var(--color-text-muted)] text-sm hover:text-[var(--color-ink)] transition-colors">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <nav aria-label="Atención al cliente">
            <h3 className="font-ui font-semibold text-[var(--color-ink)] mb-4">Atención al cliente</h3>
            <ul className="space-y-2">
              {FOOTER_LINKS.cliente.map((link) => (
                <li key={link.path}>
                  <Link to={link.path} className="text-[var(--color-text-muted)] text-sm hover:text-[var(--color-ink)] transition-colors">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <nav aria-label="Legal">
            <h3 className="font-ui font-semibold text-[var(--color-ink)] mb-4">Legal</h3>
            <ul className="space-y-2">
              {FOOTER_LINKS.legal.map((link) => (
                <li key={link.path}>
                  <Link to={link.path} className="text-[var(--color-text-muted)] text-sm hover:text-[var(--color-ink)] transition-colors">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        </div>

        <div className="mt-12 lg:mt-16 pt-8 lg:pt-12 border-t border-[var(--color-border)]">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div className="flex items-center gap-4">
              <span className="text-[var(--color-text-muted)] text-sm">Síguenos:</span>
              <div className="flex items-center gap-3">
                {SOCIAL_LINKS.map((social) => (
                  <a key={social.label} href={social.href} target="_blank" rel="noopener noreferrer" aria-label={social.label} className="text-[var(--color-text-muted)] hover:text-[var(--color-champagne)] transition-colors">
                    <social.icon className="h-5 w-5" aria-hidden="true" />
                  </a>
                ))}
              </div>
            </div>

            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 text-center md:text-left">
              <p className="text-[var(--color-text-muted)] text-sm">© {currentYear} Perfumes EYE. Todos los derechos reservados.</p>
              <div className="flex items-center justify-center md:justify-end gap-4 text-[var(--color-text-muted)] text-sm">
                <span className="flex items-center gap-1">
                  <Shield className="h-3.5 w-3.5 text-[var(--color-champagne)]" aria-hidden="true" />
                  Compra segura
                </span>
                <span className="flex items-center gap-1">
                  <Truck className="h-3.5 w-3.5 text-[var(--color-champagne)]" aria-hidden="true" />
                  Envío gratis +$1,500 MXN
                </span>
                <span className="flex items-center gap-1">
                  <Heart className="h-3.5 w-3.5 text-[var(--color-champagne)]" aria-hidden="true" />
                  Hecho con pasión
                </span>
              </div>
            </div>
          </div>
        </div>
      </Container>
    </footer>
  );
}