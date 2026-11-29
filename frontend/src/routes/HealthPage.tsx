import { useEffect, useState } from 'react'
import { CheckCircle, XCircle, Loader2, Database, Server, Wifi } from 'lucide-react'

interface HealthStatus { status: string; application: string }
interface ApiStatus { status: string; version: string; currency: string; market: string }
interface HealthCheck { label: string; status: 'checking' | 'healthy' | 'unhealthy'; icon: React.ReactNode; details?: string }

export function HealthPage() {
  const [health, setHealth] = useState<HealthStatus | null>(null)
  const [apiStatus, setApiStatus] = useState<ApiStatus | null>(null)
  const [checks, setChecks] = useState<HealthCheck[]>([
    { label: 'Frontend', status: 'healthy', icon: <CheckCircle className="h-5 w-5 text-green-500" />, details: 'React + TypeScript + Vite' },
    { label: 'Backend API', status: 'checking', icon: <Loader2 className="h-5 w-5 text-gold animate-spin" /> },
    { label: 'Base de Datos', status: 'checking', icon: <Loader2 className="h-5 w-5 text-gold animate-spin" /> },
    { label: 'Configuración', status: 'checking', icon: <Loader2 className="h-5 w-5 text-gold animate-spin" /> },
  ])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const [healthRes, statusRes] = await Promise.all([
          fetch('/api/health').catch(() => null),
          fetch('/api/v1/status').catch(() => null),
        ])
        if (healthRes?.ok) {
          const data = await healthRes.json()
          setHealth(data)
          setChecks(prev => prev.map(c => c.label === 'Backend API' ? { ...c, status: 'healthy', icon: <CheckCircle className="h-5 w-5 text-green-500" />, details: data.application } : c))
        } else {
          setChecks(prev => prev.map(c => c.label === 'Backend API' ? { ...c, status: 'unhealthy', icon: <XCircle className="h-5 w-5 text-red-500" />, details: 'No responde' } : c))
        }
        if (statusRes?.ok) {
          const data = await statusRes.json()
          setApiStatus(data)
          setChecks(prev => prev.map(c => c.label === 'Configuración' ? { ...c, status: 'healthy', icon: <CheckCircle className="h-5 w-5 text-green-500" />, details: `v${data.version} | ${data.currency} | ${data.market}` } : c))
        } else {
          setChecks(prev => prev.map(c => c.label === 'Configuración' ? { ...c, status: 'unhealthy', icon: <XCircle className="h-5 w-5 text-red-500" />, details: 'No disponible' } : c))
        }
      } catch (err) {
        setError('Error al verificar el estado del sistema')
        setChecks(prev => prev.map(c => c.status === 'checking' ? { ...c, status: 'unhealthy', icon: <XCircle className="h-5 w-5 text-red-500" /> } : c))
      } finally { setLoading(false) }
    }
    fetchHealth()
    const interval = setInterval(fetchHealth, 30000)
    return () => clearInterval(interval)
  }, [])

  const allHealthy = checks.every(c => c.status === 'healthy')

  return (
    <div className="min-h-[calc(100vh-200px)] flex items-center justify-center py-12 px-4">
      <div className="w-full max-w-3xl">
        <div className="text-center mb-10">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-full mb-4" style={{ backgroundColor: allHealthy ? 'rgba(34, 197, 94, 0.1)' : 'rgba(239, 68, 68, 0.1)' }}>
            {allHealthy ? <CheckCircle className="h-10 w-10 text-green-500" /> : <XCircle className="h-10 w-10 text-red-500" />}
          </div>
          <h1 className="text-3xl font-bold text-text mb-2">Estado del Sistema</h1>
          <p className="text-text-muted">{allHealthy ? 'Todos los sistemas operativos' : 'Algunos servicios requieren atención'}</p>
        </div>
        {error && <div className="mb-6 p-4 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm">{error}</div>}
        <div className="space-y-3" role="list" aria-label="Verificaciones de salud del sistema">
          {checks.map((check) => (
            <article key={check.label} className="flex items-center gap-4 p-4 rounded-lg bg-surface-light border border-border transition-all" role="listitem">
              <div className="flex-shrink-0 w-10 h-10 flex items-center justify-center rounded-lg" style={{ backgroundColor: check.status === 'healthy' ? 'rgba(34, 197, 94, 0.1)' : check.status === 'unhealthy' ? 'rgba(239, 68, 68, 0.1)' : 'rgba(212, 168, 67, 0.1)' }}>{check.icon}</div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <h3 className="font-medium text-text truncate">{check.label}</h3>
                  {check.status === 'checking' && <span className="text-xs px-2 py-0.5 rounded-full bg-gold/20 text-gold">Verificando...</span>}
                  {check.status === 'healthy' && <span className="text-xs px-2 py-0.5 rounded-full bg-green-500/20 text-green-400">Saludable</span>}
                  {check.status === 'unhealthy' && <span className="text-xs px-2 py-0.5 rounded-full bg-red-500/20 text-red-400">No disponible</span>}
                </div>
                {check.details && <p className="text-sm text-text-muted mt-1">{check.details}</p>}
              </div>
              <div className="flex items-center gap-2 text-text-muted">
                {check.label === 'Backend API' && <Server className="h-5 w-5" />}
                {check.label === 'Base de Datos' && <Database className="h-5 w-5" />}
                {check.label === 'Configuración' && <Wifi className="h-5 w-5" />}
              </div>
            </article>
          ))}
        </div>
        {apiStatus && (
          <div className="mt-8 p-6 rounded-xl bg-surface-light border border-border">
            <h2 className="text-lg font-semibold text-text mb-4">Detalles de la API</h2>
            <dl className="grid grid-cols-2 gap-4 text-sm">
              <div><dt className="text-text-muted">Versión</dt><dd className="text-text font-mono">{apiStatus.version}</dd></div>
              <div><dt className="text-text-muted">Moneda</dt><dd className="text-text">{apiStatus.currency}</dd></div>
              <div><dt className="text-text-muted">Mercado</dt><dd className="text-text">{apiStatus.market}</dd></div>
              <div><dt className="text-text-muted">Estado</dt><dd className="text-text capitalize">{apiStatus.status}</dd></div>
            </dl>
          </div>
        )}
        {health && (
          <div className="mt-6 p-6 rounded-xl bg-surface-light border border-border">
            <h2 className="text-lg font-semibold text-text mb-4">Health Check Básico</h2>
            <dl className="grid grid-cols-2 gap-4 text-sm">
              <div><dt className="text-text-muted">Estado</dt><dd className="text-text capitalize">{health.status}</dd></div>
              <div><dt className="text-text-muted">Aplicación</dt><dd className="text-text">{health.application}</dd></div>
            </dl>
          </div>
        )}
        <div className="mt-8 text-center">
          <button onClick={() => window.location.reload()} className="inline-flex items-center gap-2 px-6 py-3 border border-border text-text font-medium rounded-lg hover:bg-border transition-colors" disabled={loading}>
            {loading && <Loader2 className="h-4 w-4 animate-spin" />}
            <span>Actualizar estado</span>
          </button>
        </div>
      </div>
    </div>
  )
}