import { MessageCircle } from 'lucide-react';
import { Button } from '../ui/Button';
import { createWhatsAppUrl, WHATSAPP_MESSAGES } from '../../config/contact';

interface WhatsAppConciergeButtonProps {
  sourceContext: 'product_detail' | 'cart' | 'checkout' | 'order_confirmation' | 'floating_concierge';
  productName?: string;
  variantId?: number;
  quantity?: number;
  cartId?: number;
  orderId?: number;
  orderNumber?: string;
  className?: string;
  children?: React.ReactNode;
}

export function WhatsAppConciergeButton({
  className = '',
  sourceContext,
  productName,
  orderNumber,
  children,
}: WhatsAppConciergeButtonProps) {
  const handleClick = () => {
    let message: string = WHATSAPP_MESSAGES.general;

    switch (sourceContext) {
      case 'product_detail':
        message = productName
          ? WHATSAPP_MESSAGES.productInquiry(productName)
          : WHATSAPP_MESSAGES.general;
        break;
      case 'cart':
        message = WHATSAPP_MESSAGES.cartInquiry;
        break;
      case 'checkout':
        message = WHATSAPP_MESSAGES.cartInquiry;
        break;
      case 'order_confirmation':
        message = orderNumber
          ? WHATSAPP_MESSAGES.orderInquiry(orderNumber)
          : WHATSAPP_MESSAGES.general;
        break;
      case 'floating_concierge':
      default:
        message = WHATSAPP_MESSAGES.general;
        break;
    }

    window.open(createWhatsAppUrl(message), '_blank', 'noopener,noreferrer');
  };

  return (
    <Button
      variant="whatsapp"
      size="md"
      leftIcon={<MessageCircle className="w-5 h-5" aria-hidden="true" />}
      onClick={handleClick}
      className={className}
      aria-label="Contactar por WhatsApp"
    >
      {children ?? 'Asesor WhatsApp'}
    </Button>
  );
}