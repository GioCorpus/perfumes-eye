import { Sparkles, MapPin, Shield, Heart, Award, Leaf } from 'lucide-react';
import { Container } from '../components/ui';
import { Button } from '../components/ui/Button';
import { createWhatsAppUrl, WHATSAPP_MESSAGES } from '../config/contact';

const VALUES = [
  {
    icon: Award,
    title: 'Autenticidad Garantizada',
    description: 'Cada fragancia pasa por verificación de lote, código de barras y procedencia. Cero tolerancia a imitaciones.',
  },
  {
    icon: Leaf,
    title: 'Curación Experta',
    description: 'Seleccionamos solo fragancias con desempeño probado: proyección, longevidad y evolución olfativa real.',
  },
  {
    icon: Shield,
    title: 'Compra Protegida',
    description: 'Pagos seguros, envíos asegurados y política de devolución clara. Tu confianza es nuestra prioridad.',
  },
  {
    icon: Heart,
    title: 'Hecho con Pasión',
    description: 'Somos entusiastas de la perfumería. Probamos, comparamos y recomendamos lo que nosotros mismos usamos.',
  },
];

const MILESTONES = [
  { year: '2023', title: 'Nace Perfumes EYE', description: 'Iniciamos como curadores de fragancias árabes auténticas para el mercado mexicano.' },
  { year: '2024a', title: 'Catálogo de Diseñador', description: 'Expandimos a casas de diseño icónicas: Chanel, Dior, Tom Ford, Creed, YSL.' },
  { year: '2024b', title: 'Envíos Nacionales', description: 'Logística propia a todo México con tracking en tiempo real y empaque luxury.' },
  { year: '2025', title: 'Experiencia WhatsApp', description: 'Asesoría personalizada 1:1 para encontrar tu fragancia ideal sin salir de casa.' },
];

const TEAM_PRINCIPLES = [
  'Probamos cada fragancia antes de listarla',
  'Verificamos códigos de lote y autenticidad',
  'Respondemos dudas en < 2 horas por WhatsApp',
  'Empaque premium en cada pedido',
  'Envío gratis en compras +$1,500 MXN',
  'Devolución sin preguntas en 15 días',
];

export function NosotrosPage() {
  const handleWhatsAppClick = () => {
    window.open(createWhatsAppUrl(WHATSAPP_MESSAGES.general), '_blank', 'noopener,noreferrer');
  };

  return (
    <div className="flex flex-col min-h-screen bg-[var(--color-surface)]">
      {/* Hero Section */}
      <section className="relative min-h-[70vh] flex items-center justify-center overflow-hidden bg-gradient-to-b from-[var(--color-surface)] via-[var(--color-surface-light)] to-[var(--color-surface)]">
        <div className="absolute inset-0 bg-[url('data:image/svg+xml,%3Csvg width=%2260%22 height=%2260%22 viewBox=%220 0 60 60%22 xmlns=%22http://www.w3.org/2000/svg%22%3E%3Cg fill=%22none%22 fill-rule=%22evenodd%22%3E%3Cg fill=%22%23d4a843%22 fill-opacity=%220.03%22%3E%3Cpath d=%22M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2V6h4V4H6z%22/%3E%3C/g%3E%3C/g%3E%3C/svg%3E')] opacity-30" />
        
        <Container as="div" className="relative py-20 lg:py-28 text-center">
          <Sparkles className="mx-auto h-16 w-16 text-[var(--color-champagne)] mb-6" aria-hidden="true" />
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-[var(--color-ink)] mb-6">
            Nuestra <span className="text-[var(--color-champagne)]">Historia</span>
          </h1>
          <p className="text-lg sm:text-xl text-[var(--color-text-muted)] mb-10 max-w-3xl mx-auto leading-relaxed">
            Perfumes EYE nace de una obsesión: que cada persona en México pueda acceder a fragancias 
            auténticas, verificadas y seleccionadas con criterio experto. Sin intermediarios opacos, 
            sin sorpresas en el frasco.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button variant="whatsapp" size="lg" leftIcon={<MapPin className="h-5 w-5" aria-hidden="true" />} onClick={handleWhatsAppClick}>
              Asesoría Personalizada
            </Button>
            <Button variant="outline" size="lg" onClick={() => document.getElementById('catalogo')?.scrollIntoView({ behavior: 'smooth' })}>
              Ver Catálogo
            </Button>
          </div>
        </Container>
      </section>

      {/* Mission & Values */}
      <section id="valores" data-testid="valores-section" className="py-20 lg:py-28 bg-[var(--color-surface-light)]">
        <Container as="section" className="max-w-7xl">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-[var(--color-ink)] mb-4">Lo que nos define</h2>
            <p className="text-[var(--color-text-muted)] max-w-2xl mx-auto">Cuatro pilares que guían cada decisión, cada selección y cada envío.</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {VALUES.map((value) => (
              <article key={value.title} className="group p-6 rounded-xl bg-[var(--color-surface)] border border-[var(--color-border)] hover:border-[var(--color-champagne)]/50 transition-all duration-300">
                <div className="inline-flex items-center justify-center w-14 h-14 rounded-lg bg-[var(--color-champagne-subtle)] text-[var(--color-champagne)] mb-4 group-hover:bg-[var(--color-champagne)] group-hover:text-[var(--color-ink)] transition-colors">
                  <value.icon className="h-7 w-7" aria-hidden="true" />
                </div>
                <h3 className="text-lg font-semibold text-[var(--color-ink)] mb-2">{value.title}</h3>
                <p className="text-[var(--color-text-muted)]">{value.description}</p>
              </article>
            ))}
          </div>
        </Container>
      </section>
      {/* Timeline / Journey */}
      <section id="historia" data-testid="historia-section" className="py-20 lg:py-28 bg-[var(--color-surface)]">
        <Container as="section" className="max-w-7xl">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-[var(--color-ink)] mb-4">Nuestro camino</h2>
            <p className="text-[var(--color-text-muted)] max-w-2xl mx-auto">Hitos que marcan nuestra evolución como curadores de fragancias en México.</p>
          </div>
          <div className="relative">
            <div className="absolute left-1/2 transform -translate-x-1/2 h-full w-0.5 bg-[var(--color-border)] hidden lg:block" />
            <div className="space-y-12">
              {MILESTONES.map((milestone) => (
                <div key={milestone.year} className="relative flex flex-col lg:flex-row lg:items-center gap-8">
                  <div className="flex-1 lg:w-1/2 lg:pr-12 text-right lg:text-right order-2 lg:order-1">
                    <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-[var(--color-champagne)] text-[var(--color-ink)] font-bold text-lg mb-4 mx-auto lg:mx-0 lg:ml-auto relative z-10">
                      {milestone.year}
                    </div>
                    <h3 className="text-xl font-semibold text-[var(--color-ink)] mb-2">{milestone.title}</h3>
                    <p className="text-[var(--color-text-muted)]">{milestone.description}</p>
                  </div>
                  <div className="flex-1 lg:w-1/2 lg:pl-12 order-1 lg:order-2">
                    <div className="p-6 rounded-xl bg-[var(--color-surface-light)] border border-[var(--color-border)] relative">
                      <div className="absolute -top-3 left-1/2 transform -translate-x-1/2 w-6 h-6 rounded-full bg-[var(--color-champagne)] border-4 border-[var(--color-surface)] hidden lg:block" />
                      <div className="flex items-center gap-3 text-sm text-[var(--color-text-muted)]">
                        <Sparkles className="h-5 w-5 text-[var(--color-champagne)]" aria-hidden="true" />
                        <span>Hito verificado</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </Container>
      </section>

      {/* Principles / Commitment */}
      <section id="compromiso" data-testid="compromiso-section" className="py-20 lg:py-28 bg-[var(--color-surface-light)]">
        <Container as="section" className="max-w-7xl">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-[var(--color-ink)] mb-4">Nuestro compromiso contigo</h2>
            <p className="text-[var(--color-text-muted)] max-w-2xl mx-auto">No son promesas, son prácticas diarias que puedes verificar en cada pedido.</p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {TEAM_PRINCIPLES.map((principle, index) => (
              <div key={index} className="flex items-start gap-4 p-5 rounded-xl bg-[var(--color-surface)] border border-[var(--color-border)] hover:border-[var(--color-champagne)]/50 transition-colors">
                <div className="flex-shrink-0 w-8 h-8 rounded-full bg-[var(--color-champagne-subtle)] flex items-center justify-center">
                  <Shield className="h-5 w-5 text-[var(--color-champagne)]" aria-hidden="true" />
                </div>
                <p className="text-[var(--color-text-muted)] text-sm leading-relaxed">{principle}</p>
              </div>
            ))}
          </div>
        </Container>
      </section>

      {/* CTA */}
      <section className="py-20 lg:py-28 bg-gradient-to-b from-[var(--color-surface)] via-[var(--color-surface-light)] to-[var(--color-surface)]">
        <Container as="section" className="max-w-3xl text-center">
          <h2 className="text-3xl sm:text-4xl font-bold text-[var(--color-ink)] mb-4">¿Listo para encontrar tu fragancia?</h2>
          <p className="text-[var(--color-text-muted)] mb-8 max-w-2xl mx-auto">
            Nuestro equipo está listo para guiarte. Escríbenos por WhatsApp y te recomendamos 
            según tus gustos, ocasiones y química de piel.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button variant="whatsapp" size="lg" leftIcon={<MapPin className="h-5 w-5" aria-hidden="true" />} onClick={handleWhatsAppClick}>
              Asesoría por WhatsApp
            </Button>
            <Button variant="primary" size="lg" onClick={() => document.getElementById('catalogo')?.scrollIntoView({ behavior: 'smooth' })}>
              Explorar Catálogo
            </Button>
          </div>
        </Container>
      </section>
    </div>
  );
}
