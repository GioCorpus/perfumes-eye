import { useState } from "react";
import { Outlet, Link, NavLink } from "react-router-dom";
import { Layout, Menu, X, Menu as MenuIcon, ChevronRight } from "lucide-react";
import "./AdminLayout.css";

const navItems = [
  { path: "/admin", label: "Dashboard", icon: Layout, roles: ["ADMIN", "STAFF"] },
  { path: "/admin/ordenes", label: "Órdenes", icon: Menu, roles: ["ADMIN", "STAFF"] },
  { path: "/admin/productos", label: "Productos", icon: Layout, roles: ["ADMIN", "STAFF"] },
  { path: "/admin/inventario", label: "Inventario", icon: Layout, roles: ["ADMIN", "STAFF"] },
  { path: "/admin/whatsapp", label: "WhatsApp", icon: MenuIcon, roles: ["ADMIN", "STAFF"] },
];

export function AdminLayout() {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);

  const handleMenuClick = () => {
    if (window.innerWidth < 1024) {
      setIsSidebarOpen(false);
    }
  };

  return (
    <div className="admin-layout">
      {/* Mobile menu toggle */}
      <button
        className="admin-mobile-toggle"
        onClick={() => setIsSidebarOpen(!isSidebarOpen)}
        aria-label="Toggle menu"
      >
        <MenuIcon size={24} />
      </button>

      {/* Sidebar overlay for mobile */}
      {isSidebarOpen && (
        <div className="admin-sidebar-overlay" onClick={() => setIsSidebarOpen(false)} />
      )}

      {/* Sidebar */}
      <aside className={`admin-sidebar ${isSidebarOpen ? "open" : ""}`}>
        <div className="admin-sidebar-header">
          <Link to="/admin" className="admin-brand">
            <span className="admin-brand-icon">PE</span>
            <span className="admin-brand-text">Perfumes EYE Admin</span>
          </Link>
          <button
            className="admin-sidebar-close"
            onClick={() => setIsSidebarOpen(false)}
            aria-label="Close sidebar"
          >
            <X size={20} />
          </button>
        </div>

        <nav className="admin-nav">
          <ul className="admin-nav-list">
            {navItems.map((item) => (
              <li key={item.path}>
                <NavLink
                  to={item.path}
                  className={({ isActive }) =>
                    `admin-nav-link ${isActive ? "active" : ""}`
                  }
                  onClick={handleMenuClick}
                >
                  <item.icon size={20} className="admin-nav-icon" />
                  <span className="admin-nav-label">{item.label}</span>
                  <ChevronRight size={16} className="admin-nav-chevron" />
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
      </aside>

      {/* Main content */}
      <main className="admin-main">
        <div className="admin-content">
          <Outlet />
        </div>
      </main>
    </div>
  );
}