import { MessageCircle } from 'lucide-react';
import { useState, useEffect } from 'react';
import { Button } from '../ui/Button';
import { createWhatsAppUrl, WHATSAPP_MESSAGES } from '../../config/contact';

/**
 * Floating WhatsApp button that appears on scroll
 * Respects safe areas and doesn't block important content
 */
export function WhatsAppFloatButton() {
  const [isVisible, setIsVisible] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      // Show button after scrolling 300px
      setIsVisible(window.scrollY > 300);
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    handleScroll(); // Check initial position

    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const handleClick = () => {
    window.open(createWhatsAppUrl(WHATSAPP_MESSAGES.general), '_blank', 'noopener,noreferrer');
  };

  if (!isVisible) return null;

  return (
    <div
      className="fixed bottom-6 right-6 z-50"
      role="region"
      aria-label="Asistencia por WhatsApp"
    >
      {/* Expanded tooltip */}
      <div
        className={`absolute bottom-14 right-0 w-auto transform transition-all duration-200 ${
          isExpanded ? 'opacity-100 translate-x-0 pointer-events-auto' : 'opacity-0 translate-x-4 pointer-events-none'
        }`}
        role="tooltip"
      >
        <div className="flex items-center gap-2 px-4 py-2.5 bg-ink text-white rounded-lg shadow-lg whitespace-nowrap dark:bg-white dark:text-ink">
          <MessageCircle className="w-5 h-5 text-green-400 dark:text-green-500" aria-hidden="true" />
          <span className="font-medium text-sm">Asesor WhatsApp</span>
          <kbd className="hidden sm:inline-flex px-1.5 py-0.5 text-xs bg-white/20 dark:bg-gray-800/50 rounded">Click</kbd>
        </div>
      </div>

      {/* Main floating button */}
      <Button
        variant="whatsapp"
        size="lg"
        className="relative w-14 h-14 rounded-full shadow-xl hover:shadow-2xl transition-all duration-300 hover:scale-105 flex items-center justify-center"
        onClick={handleClick}
        onMouseEnter={() => setIsExpanded(true)}
        onMouseLeave={() => setIsExpanded(false)}
        onFocus={() => setIsExpanded(true)}
        onBlur={() => setIsExpanded(false)}
        aria-label="Abrir WhatsApp"
        aria-expanded={isExpanded}
      >
        <MessageCircle className="w-8 h-8 text-white dark:text-white flex-shrink-0" aria-hidden="true" />
        {/* Pulse animation indicator */}
        <span className="absolute -inset-1 rounded-full border-2 border-green-500/50 animate-ping" aria-hidden="true" />
      </Button>
    </div>
  );
}