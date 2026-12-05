import { Link } from "react-router-dom";
import { Container, Button } from "../components/ui";
import { Home, Search, ArrowLeft } from "lucide-react";
import "./NotFoundPage.css";

export function NotFoundPage() {
  return (
    <Container className="not-found-page">
      <div className="not-found-content">
        <div className="not-found-code">404</div>
        <h1>Página no encontrada</h1>
        <p className="not-found-message">
          Lo sentimos, la página que buscas no existe o ha sido movida.
        </p>
        <div className="not-found-actions">
          <Link to="/">
            <Button variant="primary" size="lg">
              <Home size={18} className="mr-2" />
              Volver al inicio
            </Button>
          </Link>
          <Link to="/catalogo">
            <Button variant="outline" size="lg">
              <Search size={18} className="mr-2" />
              Explorar catálogo
            </Button>
          </Link>
        </div>
        <p className="not-found-hint">
          <ArrowLeft size={14} className="inline mr-1" />
          O usa el navegador para volver a la página anterior
        </p>
      </div>
    </Container>
  );
}