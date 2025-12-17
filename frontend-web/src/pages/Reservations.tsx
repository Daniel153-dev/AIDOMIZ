import React from 'react';
import { useNavigate } from 'react-router-dom';
import WebHeader from '../components/WebHeader';
import './Reservations.css';

const Reservations: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div className="page-with-header">
      <WebHeader />
      
      <main className="main-content-page">
        <div className="page-hero">
          <h1>📅 Mes Réservations</h1>
          <p>Gérez vos réservations de services en cours et passées</p>
        </div>

        <div className="content-container">
          <div className="empty-state-full">
            <svg width="120" height="120" viewBox="0 0 24 24" fill="currentColor">
              <path d="M19 3h-1V1h-2v2H8V1H6v2H5c-1.11 0-1.99.9-1.99 2L3 19c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 16H5V8h14v11zM7 10h5v5H7z"/>
            </svg>
            <h2>Aucune réservation pour le moment</h2>
            <p>Vos réservations de services apparaîtront ici</p>
            <button className="btn-primary-large" onClick={() => navigate('/recherche')}>
              Rechercher un service
            </button>
          </div>
        </div>
      </main>
    </div>
  );
};

export default Reservations;
