import React from 'react';
import { useNavigate } from 'react-router-dom';
import WebHeader from '../components/WebHeader';
import './SelectionLocalisation.css';

const SelectionLocalisation: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div className="page-with-header">
      <WebHeader />
      
      <main className="main-content-page">
        <div className="page-hero">
          <h1>�� Localisation</h1>
          <p>Sélectionnez votre localisation</p>
        </div>

        <div className="content-container">
          <div className="empty-state-full">
            <h2>Page en cours de développement</h2>
            <p>Cette fonctionnalité sera bientôt disponible</p>
            <button className="btn-primary-large" onClick={() => navigate(-1)}>
              Retour
            </button>
          </div>
        </div>
      </main>
    </div>
  );
};

export default SelectionLocalisation;
