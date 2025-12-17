import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { ArrowLeft, RefreshCw, Receipt, User, Briefcase, MessageCircle, DollarSign } from 'lucide-react';
import WebHeader from '../components/WebHeader';
import './HistoriquePaiements.css';

interface Payment {
  id: number;
  client_name: string;
  client_email: string;
  provider_name: string;
  provider_email: string;
  amount: string;
  provider_amount: string;
  platform_fee: string;
  status: string;
  created_at: string;
  conversation_id: number;
}

const API_BASE_URL = 'http://192.168.1.101:8000';

const HistoriquePaiements: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const providerId = searchParams.get('provider_id');
  const providerName = searchParams.get('provider_name');
  
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadPayments();
  }, []);

  const loadPayments = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      
      let url = `${API_BASE_URL}/api/v1/stripe/payments/`;
      if (providerId) {
        url += `?provider_id=${providerId}`;
      }
      
      console.log('🔍 Chargement historique paiements:', url);
      
      const response = await fetch(url, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      console.log('📥 Response status:', response.status);

      if (!response.ok) {
        // Essayer de lire le message d'erreur
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
          const errorData = await response.json();
          throw new Error(errorData.error || errorData.detail || `Erreur ${response.status}`);
        } else {
          throw new Error(`Erreur ${response.status}: ${response.statusText}`);
        }
      }

      const data = await response.json();
      console.log('✅ Données reçues:', data);

      setPayments(data.payments || []);
    } catch (error: any) {
      console.error('❌ Erreur chargement historique:', error);
      alert(error.message || 'Impossible de charger l\'historique');
      setPayments([]); // Définir un tableau vide en cas d'erreur
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadPayments();
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const getTitle = () => {
    if (providerName) {
      return `Paiements de ${providerName}`;
    }
    return providerId ? 'Historique des paiements' : 'Tous les paiements';
  };

  const totalAmount = payments.reduce((sum, p) => sum + parseFloat(p.amount), 0);
  const totalProviderAmount = payments.reduce((sum, p) => sum + parseFloat(p.provider_amount), 0);

  if (loading) {
    return (
      <div className="page-with-header">
        <WebHeader />
        <main className="historique-page">
          <div className="historique-header">
            <button onClick={() => navigate(-1)} className="historique-back-button">
              <ArrowLeft size={24} />
            </button>
            <h1 className="historique-title">{getTitle()}</h1>
            <div style={{ width: 40 }} />
          </div>
          <div className="historique-loading">
            <div className="spinner-large"></div>
            <p>Chargement...</p>
          </div>
        </main>
      </div>
    );
  }

  return (
    <div className="page-with-header">
      <WebHeader />
      
      <main className="historique-page">
        {/* Header */}
        <div className="historique-header">
          <button onClick={() => navigate(-1)} className="historique-back-button">
            <ArrowLeft size={24} />
          </button>
          <h1 className="historique-title">{getTitle()}</h1>
          <button onClick={onRefresh} className="historique-refresh-button" disabled={refreshing}>
            <RefreshCw size={24} className={refreshing ? 'spinning' : ''} />
          </button>
        </div>

        {/* Stats */}
        <div className="historique-stats-container">
          <div className="historique-stat-card">
            <div className="historique-stat-value">{payments.length}</div>
            <div className="historique-stat-label">Paiements</div>
          </div>
          <div className="historique-stat-card">
            <div className="historique-stat-value">{totalAmount.toFixed(2)}€</div>
            <div className="historique-stat-label">Total</div>
          </div>
          <div className="historique-stat-card">
            <div className="historique-stat-value">{totalProviderAmount.toFixed(2)}€</div>
            <div className="historique-stat-label">Part prestataire</div>
          </div>
        </div>

        {/* Content */}
        <div className="historique-content">
          {payments.length === 0 ? (
            <div className="historique-empty">
              <Receipt size={80} color="#808080" />
              <p>Aucun paiement</p>
            </div>
          ) : (
            payments.map((payment) => (
              <div key={payment.id} className="historique-payment-card">
                {/* Header */}
                <div className="historique-payment-header">
                  <div className="historique-payment-icon">
                    <DollarSign size={24} color="#28a745" />
                  </div>
                  <div className="historique-payment-header-info">
                    <div className="historique-payment-amount">{payment.amount} €</div>
                    <div className="historique-payment-date">{formatDate(payment.created_at)}</div>
                  </div>
                  <div className="historique-status-badge status-success">
                    <span>✓ Payé</span>
                  </div>
                </div>

                {/* Client info */}
                <div className="historique-info-section">
                  <div className="historique-info-row">
                    <User size={16} />
                    <span className="historique-info-label">Client :</span>
                    <span className="historique-info-value">{payment.client_name}</span>
                  </div>
                  <div className="historique-info-email">{payment.client_email}</div>
                </div>

                {/* Provider info (only for admin) */}
                {!providerId && (
                  <div className="historique-info-section">
                    <div className="historique-info-row">
                      <Briefcase size={16} />
                      <span className="historique-info-label">Prestataire :</span>
                      <span className="historique-info-value">{payment.provider_name}</span>
                    </div>
                    <div className="historique-info-email">{payment.provider_email}</div>
                  </div>
                )}

                {/* Amounts breakdown */}
                <div className="historique-amounts-section">
                  <div className="historique-amount-row">
                    <span className="historique-amount-label">Montant total</span>
                    <span className="historique-amount-value">{payment.amount} €</span>
                  </div>
                  <div className="historique-amount-row">
                    <span className="historique-amount-label">Commission (15%)</span>
                    <span className="historique-amount-fee">- {payment.platform_fee} €</span>
                  </div>
                  <div className="historique-amount-row historique-amount-row-total">
                    <span className="historique-amount-label-total">Part prestataire</span>
                    <span className="historique-amount-value-total">{payment.provider_amount} €</span>
                  </div>
                </div>

                {/* Conversation link */}
                {payment.conversation_id && (
                  <button 
                    className="historique-conversation-link"
                    onClick={() => {
                      alert(`Conversation #${payment.conversation_id}`);
                    }}
                  >
                    <MessageCircle size={16} />
                    <span>Voir la conversation</span>
                  </button>
                )}
              </div>
            ))
          )}
        </div>
      </main>
    </div>
  );
};

export default HistoriquePaiements;
