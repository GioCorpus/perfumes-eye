import { Container } from '../components/ui/Container';
import { MessageCircle, Sparkles } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { createWhatsAppUrl, WHATSAPP_MESSAGES, CONTACT } from '../config/contact';

export function ContactPage() {
  const handleWhatsAppClick = (message?: string) => {
    window.open(createWhatsAppUrl(message), '_blank', 'noopener,noreferrer');
  };

  return (
    <div className="py-12 lg:py-20">
      <Container size="lg">
        {/* Hero Section */}
        <section className="text-center mb-16 lg:mb-24">
          <Sparkles className="mx-auto h-12 w-12 text-[var(--color-champagne)] mb-4" aria-hidden="true" />
          <h1 className="font-display text-3xl sm:text-4xl lg:text-5xl font-medium text-[var(--color-ink)] mb-4 text-balance">
            Contacto
          </h1>
          <p className="font-ui text-lg text-[var(--color-text-muted)] max-w-2xl mx-auto">
            ¿Tienes dudas sobre nuestros perfumes? ¿Necesitas asesoría personalizada?
            Nuestro equipo está listo para ayudarte por WhatsApp.
          </p>
        </section>

        <div className="grid lg:grid-cols-2 gap-12 lg:gap-16">
          {/* Contact Form / WhatsApp Actions */}
          <section className="space-y-6">
            <div className="bg-[var(--color-surface-alt)] border border-[var(--color-border)] rounded-xl p-6 lg:p-8">
              <h2 className="font-display text-xl font-medium text-[var(--color-ink)] mb-2">Iniciar conversación</h2>
              <p className="text-[var(--color-text-muted)] mb-6">
                Escríbenos directamente por WhatsApp. Respondemos en horario laboral.
              </p>

              <div className="space-y-3">
                <Button
                  variant="whatsapp"
                  size="lg"
                  className="w-full"
                  leftIcon={<MessageCircle className="h-5 w-5" aria-hidden="true" />}
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.general)}
                >
                  Consultar información general
                </Button>

                <Button
                  variant="whatsapp"
                  size="md"
                  className="w-full"
                  leftIcon={<MessageCircle className="h-5 w-5" aria-hidden="true" />}
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.cartInquiry)}
                >
                  Consultar mi carrito / pedido
                </Button>

                <Button
                  variant="outline"
                  size="md"
                  className="w-full"
                  leftIcon={<MessageCircle className="h-5 w-5" aria-hidden="true" />}
                  onClick={() => handleWhatsAppClick()}
                >
                  Abrir WhatsApp sin mensaje predefinido
                </Button>
              </div>
            </div>

            {/* WhatsApp Number Display */}
            <div className="bg-[var(--color-champagne-subtle)] border border-[var(--color-champagne)]/30 rounded-xl p-6">
              <div className="flex items-center gap-4">
                <div className="flex-shrink-0 w-12 h-12 rounded-lg bg-[var(--color-champagne)]/20 flex items-center justify-center">
                  <MessageCircle className="h-6 w-6 text-[var(--color-champagne)]" aria-hidden="true" />
                </div>
                <div>
                  <p className="font-ui text-sm text-[var(--color-text-muted)] uppercase tracking-wide">WhatsApp Oficial</p>
                  <p className="font-display text-xl font-medium text-[var(--color-ink)]">
                    <a
                      href={createWhatsAppUrl()}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="hover:text-[var(--color-champagne)] transition-colors"
                    >
                      {CONTACT.whatsapp.display}
                    </a>
                  </p>
                </div>
              </div>
            </div>
          </section>
        </div>

        {/* FAQ / Help Section */}
        <section className="mt-16 lg:mt-24">
          <div className="text-center mb-12">
            <h2 className="font-display text-2xl font-medium text-[var(--color-ink)] mb-2">Preguntas frecuentes</h2>
            <p className="text-[var(--color-text-muted)]">Respuestas rápidas a consultas comunes</p>
          </div>

          <dl className="max-w-3xl mx-auto space-y-4 text-left">
            <div className="bg-[var(--color-surface-alt)] border border-[var(--color-border)] rounded-lg overflow-hidden">
              <dt className="font-ui font-medium text-[var(--color-ink)] p-5 cursor-pointer flex items-center justify-between"
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.productInquiry(""))}>
                ¿Cómo saber si un perfume es original?
                <MessageCircle className="h-5 w-5 text-[var(--color-champagne)] flex-shrink-0 ml-4" aria-hidden="true" />
              </dt>
              <dd className="px-5 pb-5 text-[var(--color-text-muted)] text-sm border-t border-[var(--color-border)]">
                Todos nuestros perfumes son 100% originales, verificados y certificados. Trabajamos directamente
                con distribuidores autorizados y marcas. Si tienes dudas sobre un producto específico,
                contáctanos por WhatsApp y te asesoramos.
              </dd>
            </div>

            <div className="bg-[var(--color-surface-alt)] border border-[var(--color-border)] rounded-lg overflow-hidden">
              <dt className="font-ui font-medium text-[var(--color-ink)] p-5 cursor-pointer flex items-center justify-between"
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.cartInquiry)}>
                ¿Cuál es el estado de mi pedido?
                <MessageCircle className="h-5 w-5 text-[var(--color-champagne)] flex-shrink-0 ml-4" aria-hidden="true" />
              </dt>
              <dd className="px-5 pb-5 text-[var(--color-text-muted)] text-sm border-t border-[var(--color-border)]">
                Escríbenos por WhatsApp con tu número de pedido y te daremos seguimiento en tiempo real.
              </dd>
            </div>

            <div className="bg-[var(--color-surface-alt)] border border-[var(--color-border)] rounded-lg overflow-hidden">
              <dt className="font-ui font-medium text-[var(--color-ink)] p-5 cursor-pointer flex items-center justify-between"
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.general)}>
                ¿Tienen tienda física?
                <MessageCircle className="h-5 w-5 text-[var(--color-champagne)] flex-shrink-0 ml-4" aria-hidden="true" />
              </dt>
              <dd className="px-5 pb-5 text-[var(--color-text-muted)] text-sm border-t border-[var(--color-border)]">
                Sí, contamos con tienda física en <strong>Mexicali, Baja California</strong>.
                También realizamos envíos a todo México con seguimiento en tiempo real.
              </dd>
            </div>

            <div className="bg-[var(--color-surface-alt)] border border-[var(--color-border)] rounded-lg overflow-hidden">
              <dt className="font-ui font-medium text-[var(--color-ink)] p-5 cursor-pointer flex items-center justify-between"
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.general)}>
                ¿Cómo funcionan los envíos gratis?
                <MessageCircle className="h-5 w-5 text-[var(--color-champagne)] flex-shrink-0 ml-4" aria-hidden="true" />
              </dt>
              <dd className="px-5 pb-5 text-[var(--color-text-muted)] text-sm border-t border-[var(--color-border)]">
                Envío gratis en compras superiores a $1,500 MXN. Para pedidos menores, el costo se calcula
                al momento del checkout según tu código postal.
              </dd>
            </div>
          </dl>
        </section>
      </Container>
    </div>
  );
}
