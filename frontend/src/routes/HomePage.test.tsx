import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { HomePage } from './HomePage'
import { describe, it, expect } from 'vitest'

describe('HomePage', () => {
  it('renders the main heading', () => {
    render(
      <BrowserRouter>
        <HomePage />
      </BrowserRouter>
    )
    expect(screen.getByText(/Perfumes EYE/i)).toBeInTheDocument()
  })

  it('renders feature cards', () => {
    render(
      <BrowserRouter>
        <HomePage />
      </BrowserRouter>
    )
    expect(screen.getByText('Fragancias Auténticas')).toBeInTheDocument()
    expect(screen.getByText('Compra Segura')).toBeInTheDocument()
    expect(screen.getByText('Envíos a Todo México')).toBeInTheDocument()
    expect(screen.getByText('Experiencia Luxury')).toBeInTheDocument()
  })
})