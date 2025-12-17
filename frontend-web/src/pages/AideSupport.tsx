import React from 'react';
import { useNavigate } from 'react-router-dom';
import WebHeader from '../components/WebHeader';
import './AideSupport.css';

const AideSupport: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div className="page-with-header">
      <WebHeader />
      
      <main className="main-content-page">
        <div className="page-hero">
          <h1>❓ Aide & Support</h1>
          <p>Besoin d'aide ? Contactez notre support</p>
        </div>

        <div className="content-container">
          <div className="empty-state-full">
            <h2>Page en cours de développement</h2>
            <p>Cette fonctionnalité sera bientôt disponible</p>
          </div>
        </div>
      </main>
    </div>
  );
};

export default AideSupport;
