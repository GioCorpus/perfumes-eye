import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui';
import { Eye, EyeOff, Loader2, Sparkles } from 'lucide-react';

const API_URL = 'http://127.0.0.1:8000/api/v1/auth/login';

export function LoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState('admin@perfumeseye.com');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = sessionStorage.getItem('admin_token');
    if (token) {
      navigate('/admin/dashboard', { replace: true });
    }
  }, [navigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) {
        throw new Error('Credenciales incorrectas');
      }

      const data = await response.json();
      sessionStorage.setItem('admin_token', data.access_token);
      navigate('/admin/dashboard', { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error al iniciar sesión');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-admin-bg px-4">
      <div className="w-full max-w-md">
        <div className="bg-admin-surface border border-admin-border rounded-2xl p-8 sm:p-10 shadow-[0_4px_24px_rgba(0,0,0,0.4)]">
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-xl bg-gradient-to-br from-admin-accent to-admin-accent2 mb-4">
              <Sparkles className="h-9 w-9 text-admin-bg" aria-hidden="true" />
            </div>
            <h1 className="font-display text-2xl sm:text-3xl font-medium text-admin-text tracking-tight">
              Perfumes EYE
            </h1>
            <p className="mt-2 text-admin-text2">Panel Administrativo</p>
          </div>

          {error && (
            <div
              className="mb-6 p-3 rounded-lg bg-admin-red/15 border border-admin-red/30 text-admin-red text-sm text-center"
              role="alert"
            >
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5" noValidate>
            <div>
              <label
                htmlFor="email"
                className="block text-sm font-medium text-admin-text2 mb-1.5"
              >
                Email
              </label>
              <input
                type="email"
                id="email"
                name="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="admin@perfumeseye.com"
                required
                disabled={loading}
                className="w-full px-4 py-3 rounded-lg bg-admin-surface2 border border-admin-border text-admin-text placeholder-admin-text3 focus:border-admin-accent focus:ring-2 focus:ring-admin-accent/20 focus:outline-none transition-all disabled:opacity-50"
              />
            </div>

            <div>
              <label
                htmlFor="password"
                className="block text-sm font-medium text-admin-text2 mb-1.5"
              >
                Contraseña
              </label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  id="password"
                  name="password"
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  required
                  disabled={loading}
                  className="w-full px-4 py-3 rounded-lg bg-admin-surface2 border border-admin-border text-admin-text placeholder-admin-text3 focus:border-admin-accent focus:ring-2 focus:ring-admin-accent/20 focus:outline-none transition-all disabled:opacity-50 pr-12"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  disabled={loading}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-admin-text3 hover:text-admin-text transition-colors disabled:opacity-50"
                  aria-label={showPassword ? 'Ocultar contraseña' : 'Mostrar contraseña'}
                  aria-pressed={showPassword}
                >
                  {showPassword ? (
                    <EyeOff className="h-5 w-5" aria-hidden="true" />
                  ) : (
                    <Eye className="h-5 w-5" aria-hidden="true" />
                  )}
                </button>
              </div>
            </div>

            <Button
              type="submit"
              variant="champagne"
              size="lg"
              isLoading={loading}
              className="w-full"
              disabled={loading}
            >
              {loading ? (
                <>
                  <Loader2 className="h-5 w-5 animate-spin" aria-hidden="true" />
                  Iniciando sesión...
                </>
              ) : (
                'Iniciar sesión'
              )}
            </Button>
          </form>

          <p className="mt-6 text-center text-xs text-admin-text3">
            Credenciales: admin@perfumeseye.com / Admin2024!
          </p>
        </div>
      </div>
    </div>
  );
}