import { useState, useEffect } from 'react';
import { Product } from '../services/productApi';
import { fetchProduct, fetchRelatedProducts } from '../services/productApi';

export function useProduct(slug: string | undefined) {
  const [product, setProduct] = useState<Product | null>(null);
  const [relatedProducts, setRelatedProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!slug) {
      setLoading(false);
      setError('Slug no proporcionado');
      return;
    }

    let cancelled = false;

    async function loadProduct() {
      setLoading(true);
      setError(null);

      try {
        const [productData, relatedData] = await Promise.all([
          fetchProduct(slug as string),
          fetchRelatedProducts(slug as string, 4),
        ]);

        if (!cancelled) {
          setProduct(productData);
          setRelatedProducts(relatedData);
        }
      } catch (err) {
        if (!cancelled) {
          if (err instanceof Error) {
            if (err.message.includes('404')) {
              setError('Producto no encontrado');
            } else {
              setError(`Error: ${err.message}`);
            }
          } else {
            setError('Error desconocido al cargar el producto');
          }
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadProduct();

    return () => {
      cancelled = true;
    };
  }, [slug]);

  return { product, relatedProducts, loading, error };
}