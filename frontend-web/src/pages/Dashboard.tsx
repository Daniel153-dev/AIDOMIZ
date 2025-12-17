import React from 'react';
import { useNavigate } from 'react-router-dom';
import './Dashboard.css';

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem('user') || '{}');

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    navigate('/connexion');
  };

  return (
    <div className="dashboard-container">
      {/* Header */}
      <header className="dashboard-header">
        <div className="header-content">
          <h1 className="logo">Mandjelèt</h1>
          <nav className="nav-menu">
            <a href="#services" className="nav-link">Services</a>
            <a href="#reservations" className="nav-link">Mes Réservations</a>
            <a href="#messages" className="nav-link">Messages</a>
          </nav>
          <div className="user-menu">
            <span className="user-name">{user.prenom || 'Utilisateur'}</span>
            <button onClick={handleLogout} className="logout-btn">Déconnexion</button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="dashboard-main">
        <section className="welcome-section">
          <h2>Bienvenue sur Mandjelèt 👋</h2>
          <p>Votre plateforme de services de confiance</p>
        </section>

        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon">📋</div>
            <h3>Réservations</h3>
            <p className="stat-number">0</p>
            <span className="stat-label">réservations actives</span>
          </div>

          <div className="stat-card">
            <div className="stat-icon">⭐</div>
            <h3>Avis</h3>
            <p className="stat-number">0</p>
            <span className="stat-label">avis reçus</span>
          </div>

          <div className="stat-card">
            <div className="stat-icon">💬</div>
            <h3>Messages</h3>
            <p className="stat-number">0</p>
            <span className="stat-label">nouveaux messages</span>
          </div>

          <div className="stat-card">
            <div className="stat-icon">🎯</div>
            <h3>Services</h3>
            <p className="stat-number">0</p>
            <span className="stat-label">services disponibles</span>
          </div>
        </section>

        <section className="services-section">
          <h2>Services Populaires</h2>
          <div className="services-grid">
            <div className="service-card">
              <div className="service-icon">🧹</div>
              <h3>Ménage et Nettoyage</h3>
              <p>Entretien régulier de votre domicile</p>
              <button className="service-btn">Réserver</button>
            </div>

            <div className="service-card">
              <div className="service-icon">👶</div>
              <h3>Garde d'Enfants</h3>
              <p>Babysitting professionnel</p>
              <button className="service-btn">Réserver</button>
            </div>

            <div className="service-card">
              <div className="service-icon">🔧</div>
              <h3>Petits Travaux</h3>
              <p>Bricolage et montage</p>
              <button className="service-btn">Réserver</button>
            </div>

            <div className="service-card">
              <div className="service-icon">👔</div>
              <h3>Repassage</h3>
              <p>Service de repassage à domicile</p>
              <button className="service-btn">Réserver</button>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
};

export default Dashboard;
