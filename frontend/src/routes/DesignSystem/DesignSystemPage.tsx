import { Container } from '../../components/ui';
import { Sparkles } from 'lucide-react';

export function DesignSystemPage() {
  return (
    <div className="py-8 lg:py-12">
      <section className="mb-16 lg:mb-24 text-center">
        <Container size="md">
          <Sparkles className="mx-auto h-12 w-12 text-champagne mb-4" aria-hidden="true" />
          <h1 className="font-display text-3xl sm:text-4xl lg:text-5xl font-medium text-ink mb-4 text-balance">
            Design System
          </h1>
          <p className="font-ui text-lg text-muted max-w-2xl mx-auto">
            Sistema de diseño Modern Luxury para Perfumes EYE.
          </p>
        </Container>
      </section>
      <section className="mb-16 lg:mb-24">
        <Container>
          <section>
            <h2 className="font-display text-2xl font-medium text-ink mb-4 text-center">Paleta de colores</h2>
            <p className="text-muted text-center mb-8">Tokens exactos del sistema de diseño Modern Luxury</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              <div className="p-6 bg-surface-alt rounded-lg border border-border text-center">
                <div className="h-16 w-full bg-ink mb-3 rounded" />
                <div className="font-display text-lg text-ink">Ink</div>
                <code className="font-mono text-xs text-muted">#151515</code>
              </div>
              <div className="p-6 bg-surface-alt rounded-lg border border-border text-center">
                <div className="h-16 w-full bg-surface mb-3 rounded border border-border" />
                <div className="font-display text-lg text-ink">Surface</div>
                <code className="font-mono text-xs text-muted">#FFFFFF</code>
              </div>
              <div className="p-6 bg-surface-alt rounded-lg border border-border text-center">
                <div className="h-16 w-full bg-surface-alt mb-3 rounded border border-border" />
                <div className="font-display text-lg text-ink">Surface Alt</div>
                <code className="font-mono text-xs text-muted">#F3F3F3</code>
              </div>
              <div className="p-6 bg-surface-alt rounded-lg border border-border text-center">
                <div className="h-16 w-full bg-champagne mb-3 rounded" />
                <div className="font-display text-lg text-ink">Champagne</div>
                <code className="font-mono text-xs text-muted">#C6AE83</code>
              </div>
              <div className="p-6 bg-surface-alt rounded-lg border border-border text-center">
                <div className="h-16 w-full bg-muted mb-3 rounded" />
                <div className="font-display text-lg text-ink">Muted</div>
                <code className="font-mono text-xs text-muted">#777777</code>
              </div>
              <div className="p-6 bg-surface-alt rounded-lg border border-border text-center">
                <div className="h-16 w-full bg-border mb-3 rounded" />
                <div className="font-display text-lg text-ink">Border</div>
                <code className="font-mono text-xs text-muted">#E5E5E5</code>
              </div>
            </div>
          </section>
        </Container>
      </section>
    </div>
  );
}
