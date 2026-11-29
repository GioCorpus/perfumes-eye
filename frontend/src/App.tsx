import { Routes, Route } from 'react-router-dom'
import { Layout } from './components/Layout'
import { HomePage } from './routes/HomePage'
import { HealthPage } from './routes/HealthPage'
import { DesignSystemPage } from './routes/DesignSystem/DesignSystemPage'

export function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<HomePage />} />
        <Route path="health" element={<HealthPage />} />
        <Route path="design-system" element={<DesignSystemPage />} />
      </Route>
    </Routes>
  )
}