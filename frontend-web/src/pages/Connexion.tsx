import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_ENDPOINTS } from '../config/api';
import logo from '../assets/logo.png';
import './Connexion.css';

const Connexion: React.FC = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({ email: '', motDePasse: '' });
  const [afficherMotDePasse, setAfficherMotDePasse] = useState(false);
  const [chargement, setChargement] = useState(false);
  const [erreur, setErreur] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setChargement(true);
    setErreur('');

    try {
      const response = await fetch(API_ENDPOINTS.login, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: formData.email,
          password: formData.motDePasse,
        }),
      });

      const data = await response.json();

      if (response.ok) {
        localStorage.setItem('token', data.tokens.access);
        localStorage.setItem('refreshToken', data.tokens.refresh);
        localStorage.setItem('user', JSON.stringify(data.user));
        navigate('/profil');
      } else {
        setErreur(data.error || data.message || 'Email ou mot de passe incorrect');
      }
    } catch (error) {
      setErreur('Impossible de se connecter au serveur. Veuillez réessayer.');
    } finally {
      setChargement(false);
    }
  };

  return (
    <div className="connexion-page">
      {/* Panneau gauche - Branding et informations */}
      <div className="connexion-branding">
        <div className="branding-content">
          <div className="logo-section">
            <h1 className="brand-name">AIDOMIZ</h1>
            <p className="brand-tagline">
              La plateforme qui connecte les particuliers aux meilleurs prestataires de services
            </p>
          </div>

          <div className="features-list">
            <div className="feature-item">
              <div className="feature-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                  <polyline points="22 4 12 14.01 9 11.01"></polyline>
                </svg>
              </div>
              <div className="feature-text">
                <h3>Services vérifiés</h3>
                <p>Plus de 5000 services professionnels disponibles</p>
              </div>
            </div>

            <div className="feature-item">
              <div className="feature-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                  <circle cx="9" cy="7" r="4"></circle>
                  <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
                  <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
                </svg>
              </div>
              <div className="feature-text">
                <h3>Prestataires qualifiés</h3>
                <p>Rejoignez une communauté de 2000+ professionnels actifs</p>
              </div>
            </div>

            <div className="feature-item">
              <div className="feature-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                </svg>
              </div>
              <div className="feature-text">
                <h3>98% de satisfaction</h3>
                <p>Des milliers de clients satisfaits nous font confiance</p>
              </div>
            </div>

            <div className="feature-item">
              <div className="feature-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <circle cx="12" cy="12" r="10"></circle>
                  <polyline points="12 6 12 12 16 14"></polyline>
                </svg>
              </div>
              <div className="feature-text">
                <h3>Support 24/7</h3>
                <p>Une équipe dédiée à votre service à tout moment</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Panneau droit - Formulaire de connexion */}
      <div className="connexion-form-panel">
        <div className="form-container">
          <div className="form-header">
            <div className="logo-container">
              <img src={logo} alt="AIDMOIZ Logo" className="logo-image" />
            </div>
            <h2>Se connecter</h2>
            <p>Accédez à votre espace personnel</p>
          </div>

          <form onSubmit={handleSubmit} className="connexion-form">
            {erreur && (
              <div className="error-message">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <circle cx="12" cy="12" r="10"></circle>
                  <line x1="12" y1="8" x2="12" y2="12"></line>
                  <line x1="12" y1="16" x2="12.01" y2="16"></line>
                </svg>
                <span>{erreur}</span>
              </div>
            )}

            <div className="form-group">
              <label htmlFor="email">Adresse email</label>
              <input
                id="email"
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                placeholder="exemple@email.com"
                required
                autoComplete="email"
              />
            </div>

            <div className="form-group">
              <label htmlFor="password">Mot de passe</label>
              <div className="password-input-wrapper">
                <input
                  id="password"
                  type={afficherMotDePasse ? 'text' : 'password'}
                  value={formData.motDePasse}
                  onChange={(e) => setFormData({ ...formData, motDePasse: e.target.value })}
                  placeholder="Entrez votre mot de passe"
                  required
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  className="toggle-password-btn"
                  onClick={() => setAfficherMotDePasse(!afficherMotDePasse)}
                  aria-label={afficherMotDePasse ? 'Masquer le mot de passe' : 'Afficher le mot de passe'}
                >
                  {afficherMotDePasse ? (
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path>
                      <line x1="1" y1="1" x2="23" y2="23"></line>
                    </svg>
                  ) : (
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                      <circle cx="12" cy="12" r="3"></circle>
                    </svg>
                  )}
                </button>
              </div>
            </div>

            <div className="form-options">
              <label className="remember-me">
                <input type="checkbox" />
                <span>Se souvenir de moi</span>
              </label>
              <button type="button" className="forgot-password-link">
                Mot de passe oublié ?
              </button>
            </div>

            <button type="submit" className="submit-btn" disabled={chargement}>
              {chargement ? (
                <>
                  <span className="spinner"></span>
                  Connexion en cours...
                </>
              ) : (
                'Se connecter'
              )}
            </button>

            <div className="divider">
              <span>ou</span>
            </div>

            <div className="signup-section">
              <p>Vous n'avez pas encore de compte ?</p>
              <button
                type="button"
                className="signup-btn"
                onClick={() => navigate('/inscription')}
              >
                Créer un compte
              </button>
            </div>
          </form>

          <div className="footer-links">
            <a href="/conditions">Conditions d'utilisation</a>
            <span>•</span>
            <a href="/confidentialite">Politique de confidentialité</a>
            <span>•</span>
            <a href="/aide">Centre d'aide</a>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Connexion;
