# Perfumes 100ml Image Assets

This folder contains local product images for the **100 ml** stock fragrances displayed in the catalog.

## Naming Convention

All files follow the pattern: `{product-slug}-100ml.svg`

Where `{product-slug}` matches the `slug` field from the backend API (`/api/v1/products`).

## Current Assets (11 products + 1 fallback)

### Designer (5)
- `chanel-no-5-100ml.svg`
- `dior-sauvage-100ml.svg`
- `armani-acqua-di-gio-100ml.svg`
- `versace-bright-crystal-100ml.svg`
- `carolina-herrera-good-girl-100ml.svg`

### Arabian (6)
- `lattafa-khamrah-100ml.svg`
- `afnan-supremacy-not-only-intense-100ml.svg`
- `armaf-club-nuit-intense-man-100ml.svg`
- `rasasi-hawas-for-him-100ml.svg`
- `al-haramain-amber-oud-gold-edition-100ml.svg`
- `maison-alhambra-kismet-angel-100ml.svg`

### Fallback
- `default-bottle-100ml.svg` — used when a product image is missing

## Adding New Products

1. Add a new SVG file named `{new-product-slug}-100ml.svg` to this folder
2. The `mapProductToCard` function in `src/hooks/useProducts.ts` will automatically pick it up via the slug mapping
3. No component changes required

## Image Specifications

- **Format**: SVG (scalable, small file size, crisp at any resolution)
- **ViewBox**: `0 0 120 168` (aspect ratio ~3:4.2, optimized for `aspect-square` container)
- **Color Palette**: Uses `--color-champagne` (`#C6AE83`) for accents, brand-appropriate strokes
- **100 ml Label**: Always included in the SVG at bottom center
- **Transparency**: Works on both Light and Dark mode backgrounds

## Updating Existing Images

To replace a product image:
1. Delete the old `{slug}-100ml.svg`
2. Add the new SVG with the same filename
3. Rebuild: `npm run build`

## Fallback Behavior

If a product's mapped image fails to load (404, network error, etc.):
1. `FragranceCard` catches the error via `onError` handler
2. Shows the inline SVG placeholder (minimal 100ml bottle silhouette)
3. The placeholder also includes "100 ml" label for clarity