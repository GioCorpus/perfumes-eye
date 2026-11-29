import { Sparkles, Shield, Truck, Crown } from 'lucide-react'

export function HomePage() {
  const features = [
    {
      icon: Sparkles,
      title: 'Fragancias Auténticas',
      description: 'Perfumes árabes y de diseñador 100% originales, verificados y certificados.',
    },
    {
      icon: Shield,
      title: 'Compra Segura',
      description: 'Plataforma protegida con pagos seguros y garantía de autenticidad.',
    },
    {
      icon: Truck,
      title: 'Envíos a Todo México',
      description: 'Entrega nacional rápida y confiable con seguimiento en tiempo real.',
    },
    {
      icon: Crown,
      title: 'Experiencia Luxury',
      description: 'Diseño premium y atención personalizada para amantes de la perfumería.',
    },
  ]

  return (
    <div className="flex flex-col">
      <section className="relative min-h-[90vh] flex items-center justify-center overflow-hidden bg-gradient-to-b from-surface via-surface-light to-surface">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--color-primary)_0%,_transparent_70%)] opacity-50" />
        <div className="absolute inset-0 bg-[url('data:image/svg+xml,%3Csvg width=%2260%22 height=%2260%22 viewBox=%220 0 60 60%22 xmlns=%22http://www.w3.org/2000/svg%22%3E%3Cg fill=%22none%22 fill-rule=%22evenodd%22%3E%3Cg fill=%22%23d4a843%22 fill-opacity=%220.03%22%3E%3Cpath d=%22M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z%22/%3E%3C/g%3E%3C/g%3E%3C/svg%3E')] opacity-30" />
        
        <div className="relative mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-20 text-center">
          <div className="max-w-3xl mx-auto">
            <Sparkles className="mx-auto h-16 w-16 text-gold mb-6" aria-hidden="true" />
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-text mb-6">
              Perfumes <span className="text-gold">EYE</span>
            </h1>
            <p className="text-lg sm:text-xl text-text-muted mb-8 max-w-2xl mx-auto">
              Tu destino exclusivo para fragancias árabes auténticas y perfumes de diseñador en México.
              Calidad verificada, envíos nacionales y experiencia luxury.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <a
                href="#catalog"
                className="inline-flex items-center justify-center gap-2 px-8 py-3 bg-accent text-text font-semibold rounded-lg hover:bg-accent-light transition-colors"
              >
                Explorar Catálogo
              </a>
              <a
                href="/health"
                className="inline-flex items-center justify-center gap-2 px-8 py-3 border border-border text-text font-semibold rounded-lg hover:bg-border transition-colors"
              >
                Estado del Sistema
              </a>
            </div>
          </div>
        </div>
      </section>

      <section id="features" className="py-20 bg-surface-light">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-text mb-4">Por qué elegir Perfumes EYE</h2>
            <p className="text-text-muted max-w-2xl mx-auto">Comprometidos con la autenticidad y la excelencia en cada fragancia que entregamos.</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature) => (
              <article
                key={feature.title}
                className="group p-6 rounded-xl bg-surface border border-border hover:border-gold/50 transition-all duration-300"
              >
                <div className="inline-flex items-center justify-center w-14 h-14 rounded-lg bg-gold/10 text-gold mb-4 group-hover:bg-gold/20 transition-colors">
                  <feature.icon className="h-7 w-7" aria-hidden="true" />
                </div>
                <h3 className="text-lg font-semibold text-text mb-2">{feature.title}</h3>
                <p className="text-text-muted">{feature.description}</p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="py-20 bg-surface">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl sm:text-4xl font-bold text-text mb-4">Listo para comenzar</h2>
          <p className="text-text-muted mb-8 max-w-2xl mx-auto">
            La plataforma está en desarrollo activo. Verifica el estado del sistema y la API en la página de salud.
          </p>
          <a
            href="/health"
            className="inline-flex items-center justify-center gap-2 px-8 py-3 bg-accent text-text font-semibold rounded-lg hover:bg-accent-light transition-colors"
          >
            Ver Estado del Sistema
          </a>
        </div>
      </section>
    </div>
  )
}