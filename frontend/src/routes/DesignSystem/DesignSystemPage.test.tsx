import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { DesignSystemPage } from './DesignSystemPage'
import { describe, it, expect } from 'vitest'

describe('DesignSystemPage', () => {
  it('renders the main heading', () => {
    render(
      <BrowserRouter>
        <DesignSystemPage />
      </BrowserRouter>
    )
    expect(screen.getByText('Design System')).toBeInTheDocument()
  })

  it('renders color palette section', () => {
    render(
      <BrowserRouter>
        <DesignSystemPage />
      </BrowserRouter>
    )
    expect(screen.getByText('Paleta de colores')).toBeInTheDocument()
    expect(screen.getByText('Ink')).toBeInTheDocument()
    expect(screen.getByText('Surface')).toBeInTheDocument()
    expect(screen.getByText('Surface Alt')).toBeInTheDocument()
    expect(screen.getByText('Champagne')).toBeInTheDocument()
    expect(screen.getByText('Muted')).toBeInTheDocument()
    expect(screen.getByText('Border')).toBeInTheDocument()
  })

  it('renders color values', () => {
    render(
      <BrowserRouter>
        <DesignSystemPage />
      </BrowserRouter>
    )
    expect(screen.getByText('#151515')).toBeInTheDocument()
    expect(screen.getByText('#FFFFFF')).toBeInTheDocument()
    expect(screen.getByText('#F3F3F3')).toBeInTheDocument()
    expect(screen.getByText('#C6AE83')).toBeInTheDocument()
    expect(screen.getByText('#777777')).toBeInTheDocument()
    expect(screen.getByText('#E5E5E5')).toBeInTheDocument()
  })
})