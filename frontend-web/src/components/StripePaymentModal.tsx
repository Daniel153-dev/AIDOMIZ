import React, { useState } from 'react';
import { loadStripe } from '@stripe/stripe-js';
import {
  Elements,
  PaymentElement,
  useStripe,
  useElements,
} from '@stripe/react-stripe-js';
import { X, CreditCard, Lock } from 'lucide-react';
import './StripePaymentModal.css';

const stripePromise = loadStripe('pk_live_51SKu99RMWi9wvN5dbZAgUY1qtqLjdjUgzrmJBmjJuW6e8Nq6n0UgmkleUB6A1VSuSbnYmmeuxBIbbLa2fnRAoQ70002v1F8vqF');

interface StripePaymentModalProps {
  visible: boolean;
  onClose: () => void;
  clientSecret: string;
  amount: number;
  onSuccess: () => void;
  onError: (error: string) => void;
}

interface PaymentFormProps {
  amount: number;
  onSuccess: () => void;
  onError: (error: string) => void;
  onClose: () => void;
}

const PaymentForm: React.FC<PaymentFormProps> = ({ amount, onSuccess, onError, onClose }) => {
  const stripe = useStripe();
  const elements = useElements();
  const [processing, setProcessing] = useState(false);
  const [isReady, setIsReady] = useState(false);

  console.log('🔍 PaymentForm render - stripe:', !!stripe, 'elements:', !!elements, 'isReady:', isReady);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    console.log('🚀 handleSubmit appelé - stripe:', !!stripe, 'elements:', !!elements, 'isReady:', isReady);

    if (!stripe || !elements) {
      console.error('❌ Stripe ou Elements non disponible');
      onError('Le système de paiement n\'est pas prêt. Veuillez réessayer.');
      return;
    }

    if (!isReady) {
      console.error('❌ PaymentElement pas encore prêt');
      onError('Le formulaire de paiement n\'est pas encore prêt. Veuillez patienter quelques secondes.');
      return;
    }

    setProcessing(true);

    try {
      console.log('💳 Appel de stripe.confirmPayment...');
      
      const { error, paymentIntent } = await stripe.confirmPayment({
        elements,
        confirmParams: {
          return_url: `${window.location.origin}/don-success`,
        },
        redirect: 'if_required',
      });

      if (error) {
        console.error('❌ Erreur paiement:', error);
        setProcessing(false);
        onError(error.message || 'Une erreur est survenue');
      } else if (paymentIntent && paymentIntent.status === 'succeeded') {
        console.log('✅ Paiement réussi:', paymentIntent.id);
        setProcessing(false);
        onSuccess();
      } else {
        console.log('⚠️ Statut paiement:', paymentIntent?.status);
        setProcessing(false);
        onError('Le paiement n\'a pas pu être complété.');
      }
    } catch (err: any) {
      console.error('❌ Erreur catch:', err);
      setProcessing(false);
      onError(err.message || 'Une erreur est survenue');
    }
  };

  return (
    <form onSubmit={handleSubmit} className="stripe-payment-form">
      <div className="stripe-payment-header">
        <div className="stripe-payment-icon">
          <CreditCard size={24} color="#00BFFF" />
        </div>
        <div className="stripe-payment-title-section">
          <h3 className="stripe-payment-title">Paiement sécurisé</h3>
          <p className="stripe-payment-subtitle">Montant: {amount.toFixed(2)}€</p>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="stripe-close-button"
          disabled={processing}
        >
          <X size={24} />
        </button>
      </div>

      <div className="stripe-payment-body">
        <div className="stripe-security-badge">
          <Lock size={16} />
          <span>Paiement 100% sécurisé par Stripe</span>
        </div>

        <div style={{ position: 'relative', minHeight: '200px' }}>
          {!isReady && (
            <div className="stripe-loading-overlay">
              <div className="stripe-spinner"></div>
              <p>Chargement du formulaire de paiement...</p>
            </div>
          )}

          <div style={{ opacity: isReady ? 1 : 0, transition: 'opacity 0.3s ease' }}>
            <PaymentElement
              options={{
                layout: 'tabs',
                fields: {
                  billingDetails: {
                    name: 'auto',
                    email: 'auto',
                  },
                },
              }}
              onLoaderStart={() => {
                console.log('⏳ PaymentElement chargement démarré...');
              }}
              onReady={() => {
                console.log('✅ PaymentElement prêt - activation du bouton');
                setIsReady(true);
              }}
            />
          </div>
        </div>        <button
          type="submit"
          disabled={!stripe || !isReady || processing}
          className={`stripe-submit-button ${processing ? 'stripe-submit-button-processing' : ''}`}
        >
          {processing ? (
            <>
              <div className="stripe-spinner"></div>
              <span>Traitement en cours...</span>
            </>
          ) : (
            <>
              <Lock size={18} />
              <span>Payer {amount.toFixed(2)}€</span>
            </>
          )}
        </button>

        <div className="stripe-footer-text">
          <p>🔒 Vos informations bancaires sont sécurisées</p>
          <p>Powered by Stripe</p>
        </div>
      </div>
    </form>
  );
};

const StripePaymentModal: React.FC<StripePaymentModalProps> = ({
  visible,
  onClose,
  clientSecret,
  amount,
  onSuccess,
  onError,
}) => {
  if (!visible || !clientSecret) return null;

  const options = {
    clientSecret,
    appearance: {
      theme: 'night' as const,
      variables: {
        colorPrimary: '#00BFFF',
        colorBackground: '#2A2A2A',
        colorText: '#FFFFFF',
        colorDanger: '#dc3545',
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
        spacingUnit: '4px',
        borderRadius: '8px',
      },
      rules: {
        '.Input': {
          backgroundColor: '#1C1C1C',
          border: '1px solid #3A3A3A',
          color: '#FFFFFF',
        },
        '.Input:focus': {
          border: '1px solid #00BFFF',
          boxShadow: '0 0 0 2px rgba(0, 191, 255, 0.1)',
        },
        '.Label': {
          color: '#B0B0B0',
          fontWeight: '500',
        },
        '.Tab': {
          backgroundColor: '#1C1C1C',
          border: '1px solid #3A3A3A',
          color: '#B0B0B0',
        },
        '.Tab--selected': {
          backgroundColor: '#2A2A2A',
          border: '1px solid #00BFFF',
          color: '#00BFFF',
        },
        '.Tab:hover': {
          color: '#FFFFFF',
        },
      },
    },
  };

  return (
    <div className="stripe-modal-overlay" onClick={onClose}>
      <div className="stripe-modal-content" onClick={(e) => e.stopPropagation()}>
        <Elements stripe={stripePromise} options={options}>
          <PaymentForm
            amount={amount}
            onSuccess={onSuccess}
            onError={onError}
            onClose={onClose}
          />
        </Elements>
      </div>
    </div>
  );
};

export default StripePaymentModal;
