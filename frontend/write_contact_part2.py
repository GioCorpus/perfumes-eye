part2 = '''
        </div>

        {/* FAQ / Help Section */}
        <section className="mt-16 lg:mt-24">
          <div className="text-center mb-12">
            <h2 className="font-display text-2xl font-medium text-ink mb-2">Preguntas frecuentes</h2>
            <p className="text-muted">Respuestas rápidas a consultas comunes</p>
          </div>

          <dl className="max-w-3xl mx-auto space-y-4 text-left">
            <div className="bg-surface-alt border border-border rounded-lg overflow-hidden">
              <dt className="font-ui font-medium text-ink p-5 cursor-pointer flex items-center justify-between"
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.productInquiry(""))}>
                ¿Cómo saber si un perfume es original?
                <MessageCircle className="h-5 w-5 text-champagne flex-shrink-0 ml-4" aria-hidden="true" />
              </dt>
              <dd className="px-5 pb-5 text-muted text-sm border-t border-border">
                Todos nuestros perfumes son 100% originales, verificados y certificados. Trabajamos directamente
                con distribuidores autorizados y marcas. Si tienes dudas sobre un producto específico,
                contáctanos por WhatsApp y te asesoramos.
              </dd>
            </div>

            <div className="bg-surface-alt border border-border rounded-lg overflow-hidden">
              <dt className="font-ui font-medium text-ink p-5 cursor-pointer flex items-center justify-between"
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.cartInquiry)}>
                ¿Cuál es el estado de mi pedido?
                <MessageCircle className="h-5 w-5 text-champagne flex-shrink-0 ml-4" aria-hidden="true" />
              </dt>
              <dd className="px-5 pb-5 text-muted text-sm border-t border-border">
                Escríbenos por WhatsApp con tu número de pedido y te daremos seguimiento en tiempo real.
              </dd>
            </div>

            <div className="bg-surface-alt border border-border rounded-lg overflow-hidden">
              <dt className="font-ui font-medium text-ink p-5 cursor-pointer flex items-center justify-between"
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.general)}>
                ¿Tienen tienda física?
                <MessageCircle className="h-5 w-5 text-champagne flex-shrink-0 ml-4" aria-hidden="true" />
              </dt>
              <dd className="px-5 pb-5 text-muted text-sm border-t border-border">
                Somos una boutique 100% digital. Esto nos permite ofrecer mejores precios y mayor variedad.
                Envíos a todo México con seguimiento.
              </dd>
            </div>

            <div className="bg-surface-alt border border-border rounded-lg overflow-hidden">
              <dt className="font-ui font-medium text-ink p-5 cursor-pointer flex items-center justify-between"
                  onClick={() => handleWhatsAppClick(WHATSAPP_MESSAGES.general)}>
                ¿Cómo funcionan los envíos gratis?
                <MessageCircle className="h-5 w-5 text-champagne flex-shrink-0 ml-4" aria-hidden="true" />
              </dt>
              <dd className="px-5 pb-5 text-muted text-sm border-t border-border">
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
'''

with open('src/routes/ContactPage.tsx', 'a', encoding='utf-8') as f:
    f.write(part2)
print('Part 2 appended')