import { Routes, Route, Navigate } from 'react-router-dom'
import { Layout } from './components/Layout'
import { HomePage } from './routes/HomePage'
import { HealthPage } from './routes/HealthPage'
import { DesignSystemPage } from './routes/DesignSystem/DesignSystemPage'
import { AdminDashboard } from './components/admin'
import { LoginPage } from './routes/LoginPage'
import { ContactPage } from './routes/ContactPage'
import { ProductDetailPage } from './routes/ProductDetailPage'
import { CatalogPage } from './routes/CatalogPage'
import { NosotrosPage } from './routes/NosotrosPage'

// Protección simple de ruta admin (verifica token en memoria)
function AdminRoute({ children }: { children: React.ReactNode }) {
  const token = sessionStorage.getItem('admin_token')
  return token ? <>{children}</> : <Navigate to="/login" replace />
}

export function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<HomePage />} />
        <Route path="catalogo" element={<CatalogPage />} />
        <Route path="nosotros" element={<NosotrosPage />} />
        <Route path="health" element={<HealthPage />} />
        <Route path="contacto" element={<ContactPage />} />
        <Route path="design-system" element={<DesignSystemPage />} />
        <Route path="producto/:slug" element={<ProductDetailPage />} />
      </Route>
      <Route path="/admin/*" element={
        <AdminRoute>
          <Layout />
        </AdminRoute>
      }>
        <Route path="dashboard" element={<AdminDashboard />} />
      </Route>
      <Route path="/login" element={<LoginPage />} />
    </Routes>
  )
}