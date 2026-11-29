# Perfumes EYE Design System (M2)

## Overview

The Perfumes EYE Design System implements a **Modern Luxury** editorial aesthetic for a Mexican hybrid e-commerce platform specializing in authentic Arabian fragrances and designer perfumes.

## Design Tokens

### Color Palette

| Token | Hex | Usage |
|-------|-----|-------|
| `--color-ink` | `#151515` | Primary text, navigation, headings |
| `--color-surface` | `#FFFFFF` | Main background |
| `--color-surface-alt` | `#F3F3F3` | Cards, sections, secondary backgrounds |
| `--color-champagne` | `#C6AE83` | Accent, primary buttons, focus rings |
| `--color-muted` | `#777777` | Secondary text, placeholders, disabled states |
| `--color-border` | `#E5E5E5` | Borders, dividers, subtle separators |
| `--color-focus` | `#C6AE83` | Focus visible rings (2px champagne) |

### Typography

| Role | Font | Weights | Usage |
|------|------|---------|-------|
| Display / Editorial | `Playfair Display` | 400, 500, 600, 700 (italic 400, 500) | Headlines, hero text, brand mark |
| UI / Body / Navigation | `Inter` | 300, 400, 500, 600, 700 | Body text, navigation, UI elements, prices |
| Prices | `Inter` (tabular-nums) | 500, 600, 700 | MXN prices with tabular numerals |

Font Loading (in `index.html`):
```html
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&display=swap" rel="stylesheet">
```

### Typography Scale

| Name | Class | Sample |
|------|-------|--------|
| Display XL | `font-display text-4xl sm:text-5xl lg:text-6xl font-medium` | PERFUMES EYE |
| Display LG | `font-display text-3xl sm:text-4xl font-medium` | El arte de la fragancia |
| Display MD | `font-display text-2xl sm:text-3xl font-medium` | Colección exclusiva |
| Heading LG | `font-ui text-xl sm:text-2xl font-semibold` | Novedades |
| Heading MD | `font-ui text-lg font-semibold` | Más vendidos |
| Body LG | `font-ui text-lg` | Descripción grande |
| Body MD | `font-ui text-base` | Descripción estándar |
| Body SM | `font-ui text-sm text-muted` | Texto auxiliar |
| Caption | `font-ui text-xs text-muted` | Pie de foto, legal |
| Price | `font-ui text-2xl font-semibold tabular-nums` | $2,499 MXN |

### Spacing Scale

| Token | Value |
|-------|-------|
| `--space-xs` | 0.25rem (4px) |
| `--space-sm` | 0.5rem (8px) |
| `--space-md` | 1rem (16px) |
| `--space-lg` | 1.5rem (24px) |
| `--space-xl` | 2rem (32px) |
| `--space-2xl` | 3rem (48px) |
| `--space-3xl` | 4rem (64px) |

### Border Radius

| Token | Value |
|-------|-------|
| `--radius-sm` | 0.25rem (4px) |
| `--radius-md` | 0.5rem (8px) |
| `--radius-lg` | 0.75rem (12px) |
| `--radius-xl` | 1rem (16px) |

### Breakpoints (Mobile-First)

| Name | Min Width | Columns |
|------|-----------|---------|
| Mobile | < 640px | 1 |
| Tablet (sm) | 640px | 2 |
| Desktop (md) | 768px | 3 |
| Wide (lg) | 1024px | 4 |
| XL (xl) | 1280px | 5 |

## Core UI Primitives

### Button (`frontend/src/components/ui/Button.tsx`)

**Variants:**
- `primary` — Ink background, white text, ink border
- `outline` — Transparent, ink text/border, ink hover fill
- `champagne` — Champagne background, ink text, champagne border
- `ghost` — Transparent, surface-alt hover

**Sizes:** `sm` (px-3 py-1.5), `md` (px-5 py-2.5), `lg` (px-7 py-3)

**States:** Loading spinner, disabled, focus-visible (2px champagne ring), hover transitions

### Badge (`frontend/src/components/ui/Badge.tsx`)

**Variants:**
- `default` — Ink background, white text
- `champagne` — Champagne background, ink text
- `muted` — Surface-alt background, muted text
- `success` — Green background, white text
- `outline` — Transparent, ink text/border

**Sizes:** `sm` (px-2 py-0.5 text-xs), `md` (px-2.5 py-1 text-sm)

### SectionHeader (`frontend/src/components/ui/SectionHeader.tsx`)

Responsive section header with title, optional subtitle, and action slot.

**Props:**
- `title` (required)
- `subtitle` (optional)
- `action` (optional ReactNode)
- `align`: `left` | `center`

Responsive: stacks on mobile, inline on desktop with action on right.

### Skeleton (`frontend/src/components/ui/Skeleton.tsx`)

Animated loading placeholders with pulse animation.

**Variants:**
- `text` — Multiple lines (configurable count)
- `circular` — Avatar/circle placeholder
- `rectangular` — Generic block
- `card` — Complete card skeleton (image + 3 text lines)

### Container (`frontend/src/components/ui/Container.tsx`)

Responsive max-width wrapper with horizontal padding.

**Sizes:** `sm` (max-w-3xl), `md` (max-w-5xl), `lg` (max-w-6xl), `xl` (max-w-7xl), `full` (max-w-full)

**As:** `div` | `section` | `main` | `article`

## Layout Shell

### Header (`frontend/src/components/layout/Header.tsx`)

Responsive header with:
- Brand mark: `PERFUMES EYE` with Sparkles icon (champagne)
- Desktop navigation: Inicio, Catálogo, Nosotros, Contacto
- Cart icon (ShoppingBag)
- Mobile drawer/menu toggle with animated slide-down
- Active route highlighting (champagne)
- Sticky, backdrop-blur, border-bottom

### Footer (`frontend/src/components/layout/Footer.tsx`)

Comprehensive footer with:
- Brand positioning + tagline
- México / MXN market indicators
- 4-column navigation: Empresa, Atención al cliente, Legal
- Social links (Instagram, Facebook, Twitter, YouTube)
- Trust badges: Compra segura, Envío gratis +$1,500 MXN, Hecho con pasión
- Copyright notice