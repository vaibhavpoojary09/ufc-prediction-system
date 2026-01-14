import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { GiBoxingGlove } from 'react-icons/gi';
import './Navbar.css';

export default function Navbar() {
  const location = useLocation();

  const isActive = (path) => {
    return location.pathname === path;
  };

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <Link to="/" className="logo">
          <GiBoxingGlove className="logo-icon" />
          <span className="logo-text">StrikeSense</span>
        </Link>

        <div className="nav-links">
          <Link
            to="/"
            className={`nav-btn ${isActive('/') ? 'active' : ''}`}
          >
            Dashboard
          </Link>
          <Link
            to="/analytics"
            className={`nav-btn ${isActive('/analytics') ? 'active' : ''}`}
          >
            Analytics
          </Link>
          <Link
            to="/history"
            className={`nav-btn ${isActive('/history') ? 'active' : ''}`}
          >
            History
          </Link>
          <Link
            to="/fighter-analytics"
            className={`nav-btn ${isActive('/fighter-analytics') ? 'active' : ''}`}
          >
            Fighter Stats
          </Link>
        </div>
      </div>
    </nav>
  );
}
