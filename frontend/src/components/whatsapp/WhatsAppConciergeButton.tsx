import { MessageCircle } from "lucide-react";

interface WhatsAppConciergeButtonProps {
  sourceContext: "product_detail" | "cart" | "checkout" | "order_confirmation" | "floating_concierge";
  variantId?: number;
  quantity?: number;
  cartId?: number;
  orderId?: number;
  className?: string;
}

export function WhatsAppConciergeButton({
  className = "",
}: WhatsAppConciergeButtonProps) {
  // TODO: Implement WhatsAppHandoffModal when ready
  // Currently using props for future handoff message building
  const handleClick = () => {
    // For now, just open WhatsApp directly with a basic message
    const phoneNumber = "5216860000000"; // From environment
    const message = "Hola, me gustaría más información sobre sus productos.";
    window.open(`https://wa.me/${phoneNumber}?text=${encodeURIComponent(message)}`, "_blank");
  };

  return (
    <button
      type="button"
      onClick={handleClick}
      className={`group relative inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-neutral-900 text-white font-medium text-sm transition-all duration-200 hover:bg-neutral-800 hover:shadow-lg hover:shadow-gold-500/20 focus:outline-none focus:ring-2 focus:ring-gold-500 focus:ring-offset-2 focus:ring-offset-neutral-950 ${className}`}
      aria-label="Contactar por WhatsApp"
    >
      <MessageCircle className="w-5 h-5" aria-hidden="true" />
      <span>Asesor WhatsApp</span>
      <span className="absolute -bottom-1 left-1/2 -translate-x-1/2 w-0 h-0.5 bg-gold-500 transition-all duration-300 group-hover:w-full" aria-hidden="true" />
    </button>
  );
}