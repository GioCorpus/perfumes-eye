/**
 * Centralized contact configuration for Perfumes EYE
 * Single source of truth for all contact information
 */

export const CONTACT = {
  whatsapp: {
    number: '526863504666',
    display: '+52 686 350 4666',
    baseUrl: 'https://wa.me/526863504666',
  },
  country: 'México',
  currency: 'MXN',
} as const;

/**
 * Creates a WhatsApp URL with an optional prefilled message
 * @param message - Optional message to prefill in the chat
 * @returns Complete WhatsApp URL with encoded message
 */
export function createWhatsAppUrl(message?: string): string {
  const baseUrl = CONTACT.whatsapp.baseUrl;

  if (!message) return baseUrl;

  return `${baseUrl}?text=${encodeURIComponent(message)}`;
}

/**
 * Predefined WhatsApp messages for different contexts
 */
export const WHATSAPP_MESSAGES = {
  general: 'Hola, me interesa conocer más sobre Perfumes EYE. ¿Podrían proporcionarme información sobre sus perfumes y disponibilidad?',
  productInquiry: (productName: string) =>
    `Hola, estoy interesado/a en este perfume: ${productName}. ¿Podrían proporcionarme información sobre su precio y disponibilidad?`,
  purchaseInquiry: (productName: string) =>
    `Hola, quisiera recibir información para comprar este producto: ${productName}.`,
  cartInquiry: 'Hola, tengo productos en mi carrito y me gustaría consultar disponibilidad y opciones de envío.',
  orderInquiry: (orderNumber: string) =>
    `Hola, tengo una consulta sobre mi pedido ${orderNumber}.`,
} as const;