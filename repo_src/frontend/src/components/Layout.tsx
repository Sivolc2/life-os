/**
 * Layout - Main layout component with HyperTech navigation and content area
 */

import { Link, Outlet } from 'react-router-dom';

export default function Layout() {
  return (
    <div className="app-layout">
      <nav className="app-nav">
        <div className="nav-container">
          <Link to="/" className="nav-brand">
            <span className="brand-icon">⚡</span>
            <span className="brand-name">LifeOS</span>
          </Link>

          <div className="nav-links">
            <Link to="/" className="nav-link">
              ◈ Network Graph
            </Link>
            <a
              href="https://github.com/yourusername/life-os"
              target="_blank"
              rel="noopener noreferrer"
              className="nav-link"
            >
              ◉ System Info
            </a>
          </div>
        </div>
      </nav>

      <main className="app-main">
        <Outlet />
      </main>

      <footer className="app-footer">
        <p>
          ▸ LifeOS - NEURAL NETWORK INTERFACE v2.0 ◂
          <span className="footer-separator"> │ </span>
          Powered by HyperTech Systems
        </p>
      </footer>
    </div>
  );
}
