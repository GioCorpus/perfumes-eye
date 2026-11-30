---
name: perfumes-eye-frontend-luxury
description: Enforces Modern Luxury Design System, clean architecture separation, and TypeScript/Vitest standards
---

# Perfumes EYE Frontend Luxury Skill

## When to Use
- Implementing any frontend feature, page, or component
- Adding new UI components or design tokens
- Writing frontend tests
- Reviewing frontend PRs for design system compliance

## When NOT to Use
- Backend work (use `perfumes-eye-backend-fastapi`)
- Architectural decisions (use `perfumes-eye-architect`)
- Milestone verification (use `perfumes-eye-milestone-gatekeeper`)

## Non-Negotiable Rules

### 1. Modern Luxury Design System Tokens (src/styles/index.css)
**Colors** — Use CSS variables only, never hardcode hex:
```css
--color-ink: #151515;           /* Primary text, headings */
--color-surface: #FFFFFF;       /* Main background */
--color-surface-alt: #F3F3F3;   /* Cards, secondary backgrounds */
--color-champagne: #C6AE83;     /* Accent, primary buttons, focus rings */
--color-muted: #777777;         /* Secondary text, placeholders */
--color-border: #E5E5E5;        /* Borders, dividers */
--color-focus: #C6AE83;         /* Focus visible (2px) */
```

**Typography** — Two font families via `index.html` Google Fonts:
```css
--font-display: "Playfair Display", Georgia, serif;   /* Headlines, brand */
--font-ui: "Inter", system-ui, -apple-system, sans-serif; /* Body, UI, prices */
```
- Display text: `.font-display` utility class
- UI text: `.font-ui` (default on body)
- Prices: `tabular-nums` + `font-ui` (e.g., `text-2xl font-semibold tabular-nums`)

**Spacing Scale** — Use `--space-{xs,sm,md,lg,xl,2xl,3xl}` tokens via Tailwind config

**Border Radius** — Use `--radius-{sm,md,lg,xl}` tokens

**Breakpoints (Mobile-First)** — `sm:640px`, `md:768px`, `lg:1024px`, `xl:1280px`

### 2. Architecture Separation (Strict)
```
src/
├── app/              # Providers, app initialization
├── assets/           # Static assets (images, fonts)
├── components/
│   ├── ui/           # Design system primitives (Button, Badge, Skeleton, Container, SectionHeader)
│   └── layout/       # Header, Footer, layout shells
├── config/           # Constants, site config
├── hooks/            # Custom React hooks (useAuth, useCart, etc.)
├── lib/              # Pure utilities (currency.ts, formatters)
├── routes/           # Page components (compose features)
├── services/         # HTTP clients ONLY — no business logic, no state
├── store/            # Zustand stores (state + actions)
├── styles/           # Design tokens, global CSS
├── types/            # Shared TypeScript interfaces
└── main.tsx          # Entry point
```
- **Components** = pure UI, receive data via props, no direct API calls
- **Services** = thin fetch wrappers (`frontend/src/services/*.ts`), return typed data
- **Store** = Zustand, single source of truth for client state
- **Routes/Pages** = compose components, connect to store/services

### 3. Currency Formatting (MXN)
**Single source**: `frontend/src/lib/currency.ts`
```typescript
export function formatMXN(cents: number): string {
  return new Intl.NumberFormat('es-MX', {
    style: 'currency',
    currency: 'MXN',
    minimumFractionDigits: 2,
  }).format(cents / 100);
}
```
- **Never** format currency inline in components
- Backend sends integer cents; frontend formats for display only

### 4. TypeScript Strictness (tsconfig.json)
- `strict: true`, `noUnusedLocals: true`, `noUnusedParameters: true`
- Path alias `@/*` → `src/*`
- Shared types in `src/types/` or colocalized with component

### 5. Testing (Vitest + Testing Library)
- Colocate tests: `Component.test.tsx` next to `Component.tsx`
- Test behavior, not implementation
- Use `render`, `screen`, `userEvent` from `@testing-library/react`
- `npm run test -- --run` for CI, `npm run test` for watch mode

### 6. Build & Lint
- `npm run typecheck` → `tsc --noEmit` (must pass)
- `npm run build` → `tsc && vite build` (must pass)
- No ESLint config (TypeScript + Prettier via Vite)

---

## Step-by-Step Workflow: New Feature

### 1. Define Types (`src/types/<feature>.ts`)
```typescript
export interface ProductCardProps {
  product: ProductSummary;
  variant: ProductVariantSummary;
  onAddToCart: (variantId: number) => void;
}
```

### 2. Create API Service (`src/services/<feature>.ts`)
```typescript
import { api } from './api';

export interface CartItemResponse { ... }

export async function addToCart(variantId: number, qty: number): Promise<CartResponse> {
  const res = await api.post('/cart/items', { variant_id: variantId, quantity: qty });
  return res.data;
}
```

### 3. Create/Update Store (`src/store/<feature>.ts`)
```typescript
import { create } from 'zustand';
import { CartResponse } from '@/services/cart';

interface CartState {
  cart: CartResponse | null;
  setCart: (cart: CartResponse) => void;
  addItem: (variantId: number, qty: number) => Promise<void>;
}

export const useCartStore = create<CartState>((set, get) => ({
  cart: null,
  setCart: (cart) => set({ cart }),
  addItem: async (variantId, qty) => {
    const cart = await addToCart(variantId, qty);
    set({ cart });
  },
}));
```

### 4. Create UI Components (`src/components/<feature>/`)
```tsx
// Button is in components/ui/Button.tsx — reuse it
import { Button } from '@/components/ui/Button';

export function AddToCartButton({ variantId, onClick }: Props) {
  return <Button onClick={() => onClick(variantId)}>Agregar al carrito</Button>;
}
```

### 5. Create Page/Route (`src/routes/<FeaturePage>.tsx`)
```tsx
import { useCartStore } from '@/store/cart';
import { ProductGrid } from '@/components/catalog/ProductGrid';

export function CartPage() {
  const { cart, addItem } = useCartStore();
  return <ProductGrid onAddToCart={addItem} />;
}
```

### 6. Register Route (`src/App.tsx`)
```tsx
<Route path="cart" element={<CartPage />} />
```

### 7. Write Tests (`src/routes/<FeaturePage>.test.tsx`)
```tsx
import { render, screen } from '@testing-library/react';
import { CartPage } from './CartPage';
import { useCartStore } from '@/store/cart';

vi.mock('@/store/cart', () => ({
  useCartStore: () => ({ cart: null, addItem: vi.fn() }),
}));

test('renders empty cart message', () => {
  render(<CartPage />);
  expect(screen.getByText('Tu carrito está vacío')).toBeInTheDocument();
});
```

## Verification Checklist

```bash
cd frontend

# Type Check
npm run typecheck

# Build
npm run build

# Tests (CI mode)
npm run test -- --run

# Dev server (manual verification)
npm run dev
```

All commands must pass with **zero errors**.