import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { describe, it, expect } from 'vitest';
import { NosotrosPage } from './NosotrosPage';

function renderWithRouter() {
  return render(
    <BrowserRouter>
      <NosotrosPage />
    </BrowserRouter>
  );
}

describe('NosotrosPage', () => {
  it('renders the main heading', () => {
    renderWithRouter();
    expect(screen.getByText('Nuestra')).toBeInTheDocument();
    expect(screen.getByText('Historia')).toBeInTheDocument();
  });

  it('renders the values section', () => {
    renderWithRouter();
    expect(screen.getByText('Lo que nos define')).toBeInTheDocument();
    expect(screen.getByText('Autenticidad Garantizada')).toBeInTheDocument();
    expect(screen.getByText('Curación Experta')).toBeInTheDocument();
    expect(screen.getByText('Compra Protegida')).toBeInTheDocument();
    expect(screen.getByText('Hecho con Pasión')).toBeInTheDocument();
  });

  it('renders the timeline/milestones section', () => {
    renderWithRouter();
    expect(screen.getByText('Nuestro camino')).toBeInTheDocument();
    expect(screen.getByText('Nace Perfumes EYE')).toBeInTheDocument();
    expect(screen.getByText('Catálogo de Diseñador')).toBeInTheDocument();
    expect(screen.getByText('Envíos Nacionales')).toBeInTheDocument();
    expect(screen.getByText('Experiencia WhatsApp')).toBeInTheDocument();
  });

  it('renders the commitment section', () => {
    renderWithRouter();
    expect(screen.getByText('Nuestro compromiso contigo')).toBeInTheDocument();
    expect(screen.getByText('Probamos cada fragancia antes de listarla')).toBeInTheDocument();
    expect(screen.getByText('Verificamos códigos de lote y autenticidad')).toBeInTheDocument();
  });

  it('renders CTA buttons', () => {
    renderWithRouter();
    expect(screen.getByRole('button', { name: /Asesoría Personalizada/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Explorar Catálogo/i })).toBeInTheDocument();
  });

  it('has proper semantic structure with sections', () => {
    renderWithRouter();
    // Check for section IDs
    expect(screen.getByTestId('valores-section')).toBeInTheDocument();
    expect(screen.getByTestId('historia-section')).toBeInTheDocument();
    expect(screen.getByTestId('compromiso-section')).toBeInTheDocument();
  });
});