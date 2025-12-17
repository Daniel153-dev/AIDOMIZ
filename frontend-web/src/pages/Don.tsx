import React, { useState } from 'react';
import { Heart, CheckCircle } from 'lucide-react';
import WebHeader from '../components/WebHeader';
import StripePaymentModal from '../components/StripePaymentModal';
import './Don.css';

const API_BASE_URL = 'http://192.168.1.101:8000';

const Don: React.FC = () => {
  
  const [montantSlider, setMontantSlider] = useState(50); // Montant par défaut: 50€
  const [message, setMessage] = useState('');
  const [chargement, setChargement] = useState(false);
  const [showStripeModal, setShowStripeModal] = useState(false);
  const [clientSecret, setClientSecret] = useState<string>('');

  const montantFinal = montantSlider;

  const initialiserPaiement = async () => {
    // Protection contre les doubles clics
    if (chargement) {
      console.log('⚠️ Paiement déjà en cours, ignoré');
      return;
    }

    if (montantFinal < 1) {
      alert('Le montant minimum est de 1€');
      return;
    }

    if (montantFinal > 999999.99) {
      alert(
        'Le montant maximum par transaction est de 999,999.99€.\n\nPour des dons de montants supérieurs, veuillez nous contacter directement.\n\nMerci de votre générosité ! 🙏'
      );
      return;
    }

    // Sauvegarder les valeurs
    const montant = montantFinal;
    const messageDon = message;

    setChargement(true);

    try {
      console.log('💳 Création du PaymentIntent pour don...');
      const token = localStorage.getItem('token');
      console.log('🔑 Token récupéré:', token ? `${token.substring(0, 20)}...` : 'null');

      // 1. Créer le Payment Intent
      const response = await fetch(`${API_BASE_URL}/api/v1/auth/payment/create-donation-intent/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          amount: montant,
          message: messageDon,
        }),
      });

      console.log('📡 Response status:', response.status);

      if (!response.ok) {
        const errorData = await response.json();
        console.log('❌ Erreur backend:', errorData);
        throw new Error(errorData.error || 'Erreur lors de la création du paiement');
      }

      const data = await response.json();
      console.log('✅ PaymentIntent créé:', data.paymentIntentId);
      console.log('✅ Client Secret:', data.clientSecret);

      // 2. Définir le client secret et attendre un instant
      setClientSecret(data.clientSecret);
      
      // Attendre que React mette à jour l'état avant d'ouvrir le modal
      setTimeout(() => {
        setShowStripeModal(true);
        setChargement(false);
      }, 100);

    } catch (error: any) {
      console.error('❌ Erreur paiement:', error);
      alert(error.message || 'Une erreur est survenue lors du paiement');
      setChargement(false);
    }
  };

  const handlePaymentSuccess = async () => {
    console.log('✅ Paiement réussi, fermeture du modal...');
    setShowStripeModal(false);
    
    alert(`🎉 Merci !\n\nVotre don de ${montantFinal.toFixed(2)}€ a été reçu avec succès. Nous vous en sommes très reconnaissants !`);
    
    // Réinitialiser le formulaire
    setMontantSlider(50);
    setMessage('');
  };

  const handlePaymentError = (error: string) => {
    console.error('❌ Erreur paiement:', error);
    setShowStripeModal(false);
    
    if (error !== 'Canceled' && error !== 'Payment canceled') {
      alert(`Erreur de paiement: ${error}`);
    }
  };

  const getMontantLabel = () => {
    if (montantSlider < 50) return '🌱 Petit don';
    if (montantSlider < 200) return '💚 Don généreux';
    if (montantSlider < 500) return '⭐ Don important';
    return '🌟 Don exceptionnel !';
  };

  return (
    <div className="page-with-header">
      <WebHeader />
      
      <main className="don-page">
        {/* Section d'introduction */}
        <div className="don-intro-card">
          <div className="don-icon-container">
            <Heart size={50} color="#00BFFF" fill="#00BFFF" />
          </div>
          <h1 className="don-intro-title">Soutenez Mandjelet</h1>
          <p className="don-intro-text">
            Votre générosité nous aide à améliorer l'application et à offrir de meilleurs services à notre communauté. Merci de votre soutien ! ❤️
          </p>
        </div>

        {/* Montant avec slider */}
        <div className="don-section">
          <h2 className="don-section-title">Montant du don</h2>
          
          {/* Affichage du montant */}
          <div className="don-montant-display">
            <div className="don-montant-value">{montantSlider.toFixed(0)}€</div>
            <div className="don-montant-label">{getMontantLabel()}</div>
          </div>
          
          {/* Jauge de progression visuelle */}
          <div className="don-gauge-container">
            <div className="don-gauge-background">
              <div 
                className="don-gauge-fill"
                style={{ width: `${(montantSlider / 999) * 100}%` }}
              />
            </div>
          </div>
          
          {/* Slider HTML */}
          <input
            type="range"
            min="1"
            max="999"
            step="1"
            value={montantSlider}
            onChange={(e) => setMontantSlider(Number(e.target.value))}
            className="don-slider"
          />
          
          {/* Labels min/max */}
          <div className="don-slider-labels">
            <span className="don-slider-label-text">1€</span>
            <span className="don-slider-label-text">999€</span>
          </div>
          
          <p className="don-limit-info">
            💡 Maximum: 999€ (limite optimale pour transaction rapide)
          </p>
        </div>

        {/* Message optionnel */}
        <div className="don-section">
          <h2 className="don-section-title">Message (optionnel)</h2>
          <div className="don-textarea-container">
            <textarea
              className="don-textarea"
              placeholder="Laissez un message d'encouragement..."
              rows={4}
              value={message}
              onChange={(e) => setMessage(e.target.value)}
            />
          </div>
        </div>

        {/* Récapitulatif */}
        {montantFinal >= 1 && (
          <div className="don-recap-card">
            <div className="don-recap-row">
              <span className="don-recap-label">Montant du don</span>
              <span className="don-recap-value">{montantFinal.toFixed(2)}€</span>
            </div>
            <div className="don-separator" />
            <div className="don-recap-row">
              <span className="don-recap-total-label">Total à payer</span>
              <span className="don-recap-total-value">{montantFinal.toFixed(2)}€</span>
            </div>
          </div>
        )}

        {/* Impact du don */}
        <div className="don-impact-card">
          <h3 className="don-impact-title">🌟 Impact de votre don</h3>
          <div className="don-impact-item">
            <CheckCircle size={20} color="#28a745" />
            <span className="don-impact-text">Amélioration continue de l'application</span>
          </div>
          <div className="don-impact-item">
            <CheckCircle size={20} color="#28a745" />
            <span className="don-impact-text">Support technique 24/7</span>
          </div>
          <div className="don-impact-item">
            <CheckCircle size={20} color="#28a745" />
            <span className="don-impact-text">Nouvelles fonctionnalités</span>
          </div>
        </div>

        {/* Footer avec bouton de paiement */}
        <div className="don-footer">
          <button
            className={`don-button ${(montantFinal < 1 || chargement) ? 'don-button-disabled' : ''}`}
            onClick={initialiserPaiement}
            disabled={montantFinal < 1 || chargement}
          >
            {chargement ? (
              <div className="don-button-loading">
                <div className="don-spinner" />
                <span>Préparation du paiement...</span>
              </div>
            ) : (
              <>
                <Heart size={20} color="#FFFFFF" fill="#FFFFFF" />
                <span>
                  {montantFinal >= 1
                    ? `Donner ${montantFinal.toFixed(2)}€`
                    : 'Choisissez un montant'}
                </span>
              </>
            )}
          </button>
        </div>
      </main>

      {/* Modal Stripe */}
      <StripePaymentModal
        visible={showStripeModal}
        onClose={() => setShowStripeModal(false)}
        clientSecret={clientSecret}
        amount={montantFinal}
        onSuccess={handlePaymentSuccess}
        onError={handlePaymentError}
      />
    </div>
  );
};

export default Don;
