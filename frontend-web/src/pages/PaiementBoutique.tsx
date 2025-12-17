import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_ENDPOINTS } from '../config/api';
import './PaiementBoutique.css';

interface AccessInfo {
  access_type?: string;
  message?: string;
  days_remaining?: number;
  requires_renewal?: boolean;
  requires_payment?: boolean;
}

const PaiementBoutique: React.FC = () => {
  const navigate = useNavigate();
  const [chargement, setChargement] = useState(false);
  const [pret, setPret] = useState(true);
  const [accessInfo, setAccessInfo] = useState<AccessInfo>({});

  useEffect(() => {
    verifierStatutAcces();
  }, []);

  const verifierStatutAcces = async () => {
    try {
      const token = localStorage.getItem('userToken');
      if (!token) return;

      const response = await fetch(API_ENDPOINTS.checkShopAccess, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      const data = await response.json();
      setAccessInfo(data);
    } catch (error) {
      console.error('Erreur vérification statut:', error);
    }
  };

  const effectuerPaiement = async () => {
    if (!pret || chargement) return;

    setChargement(true);

    try {
      const token = localStorage.getItem('userToken');

      if (!token) {
        alert('Vous devez être connecté');
        navigate(-1);
        return;
      }

      alert('Paiement effectué avec succès ! Vous pouvez maintenant publier vos produits.');
      navigate('/ma-boutique');
    } catch (error) {
      console.error('Erreur paiement:', error);
      alert('Une erreur est survenue');
    } finally {
      setChargement(false);
    }
  };

  return (
    <div className="paiement-boutique-container">
      <div className="header-gradient">
        <div className="header">
          <button className="back-button" onClick={() => navigate(-1)} disabled={chargement}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/>
            </svg>
          </button>
          <h1 className="header-title">Paiement sécurisé</h1>
          <div style={{ width: '24px' }}></div>
        </div>
      </div>

      <div className="content">
        <div className="premium-badge">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/>
          </svg>
          <span>{accessInfo.requires_renewal ? 'Renouvellement' : 'Abonnement Mensuel'}</span>
        </div>

        <div className="info-card">
          <div className="icon-container">
            <svg width="52" height="52" viewBox="0 0 24 24" fill="currentColor">
              <path d="M20 6h-2.18c.11-.31.18-.65.18-1 0-1.66-1.34-3-3-3-1.05 0-1.96.54-2.5 1.35l-.5.67-.5-.68C10.96 2.54 10.05 2 9 2 7.34 2 6 3.34 6 5c0 .35.07.69.18 1H4c-1.11 0-1.99.89-1.99 2L2 19c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V8c0-1.11-.89-2-2-2zm-5-2c.55 0 1 .45 1 1s-.45 1-1 1-1-.45-1-1 .45-1 1-1zM9 4c.55 0 1 .45 1 1s-.45 1-1 1-1-.45-1-1 .45-1 1-1zm11 15H4v-2h16v2zm0-5H4V8h5.08L7 10.83 8.62 12 11 8.76l1-1.36 1 1.36L15.38 12 17 10.83 14.92 8H20v6z"/>
            </svg>
          </div>

          <h2>{accessInfo.requires_renewal ? 'Renouvelez votre abonnement' : 'Lancez votre boutique'}</h2>
          <p className="description">
            {accessInfo.requires_renewal
              ? 'Votre abonnement a expiré. Renouvelez pour continuer à vendre vos produits.'
              : accessInfo.access_type === 'trial_expired'
              ? 'Votre essai gratuit de 3 jours est terminé. Payez 1$ pour obtenir 30 jours d\'accès complet.'
              : 'Accédez immédiatement à toutes les fonctionnalités de vente en ligne pour seulement'}
          </p>

          <div className="price-container">
            <span className="currency">$</span>
            <span className="price">1</span>
            <span className="cents">,00</span>
          </div>

          <p className="sub-price">
            {accessInfo.requires_renewal ? 'Abonnement mensuel' : '30 jours d\'accès • Renouvelable'}
          </p>

          <div className="separator"></div>

          <div className="features">
            <div className="feature">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
              </svg>
              <div>
                <h4>Publication illimitée</h4>
                <p>Ajoutez autant de produits que vous voulez</p>
              </div>
            </div>

            <div className="feature">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM9 17H7v-7h2v7zm4 0h-2V7h2v10zm4 0h-2v-4h2v4z"/>
              </svg>
              <div>
                <h4>Gestion complète</h4>
                <p>Gérez facilement votre boutique</p>
              </div>
            </div>

            <div className="feature">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5l-9-4zm-2 16l-4-4 1.41-1.41L10 14.17l6.59-6.59L18 9l-8 8z"/>
              </svg>
              <div>
                <h4>Transactions sécurisées</h4>
                <p>Protection acheteur et vendeur</p>
              </div>
            </div>

            <div className="feature">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
              </svg>
              <div>
                <h4>Activation instantanée</h4>
                <p>Commencez à vendre immédiatement</p>
              </div>
            </div>
          </div>
        </div>

        {!pret && !chargement && (
          <div className="loading-container">
            <div className="loader"></div>
            <p>Préparation du paiement sécurisé...</p>
            <p className="sub-text">Connexion avec Stripe</p>
          </div>
        )}
      </div>

      <div className="footer">
        <div className="footer-content">
          <div className="total-summary">
            <div>
              <p className="total-label">Total à payer</p>
              <p className="total-sublabel">
                {accessInfo.requires_renewal ? 'Renouvellement mensuel' : 'Abonnement de 30 jours'}
              </p>
            </div>
            <p className="total-amount">1,00 $</p>
          </div>

          <button
            className={`pay-button ${(!pret || chargement) ? 'disabled' : ''}`}
            onClick={effectuerPaiement}
            disabled={!pret || chargement}
          >
            {chargement ? (
              <div className="small-loader"></div>
            ) : (
              <>
                <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M20 4H4c-1.11 0-1.99.89-1.99 2L2 18c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V6c0-1.11-.89-2-2-2zm0 14H4v-6h16v6zm0-10H4V6h16v2z"/>
                </svg>
                <span>{accessInfo.requires_renewal ? 'Renouveler maintenant' : 'Payer maintenant'}</span>
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z"/>
                </svg>
              </>
            )}
          </button>

          <div className="payment-logos">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M17.05 20.28c-.98.95-2.05.8-3.08.35-1.09-.46-2.09-.48-3.24 0-1.44.62-2.2.44-3.06-.35C2.79 15.25 3.51 7.59 9.05 7.31c1.35.07 2.29.74 3.08.8 1.18-.24 2.31-.93 3.57-.84 1.51.12 2.65.72 3.4 1.8-3.12 1.87-2.38 5.98.48 7.13-.57 1.5-1.31 2.99-2.54 4.09l.01-.01zM12.03 7.25c-.15-2.23 1.66-4.07 3.74-4.25.29 2.58-2.34 4.5-3.74 4.25z"/>
            </svg>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
            </svg>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M20 4H4c-1.11 0-1.99.89-1.99 2L2 18c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V6c0-1.11-.89-2-2-2zm0 14H4v-6h16v6zm0-10H4V6h16v2z"/>
            </svg>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PaiementBoutique;
