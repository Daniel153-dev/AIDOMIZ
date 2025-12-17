import React, { useState, useEffect } from 'react';
import { X, Wallet, TrendingUp, Clock, CheckCircle, XCircle, ChevronRight, Receipt } from 'lucide-react';
import './ModalPortefeuille.css';

interface WithdrawalHistory {
  payout_id: string;
  amount: string;
  status: 'paid' | 'pending' | 'refused' | 'approved';
  created_at: string;
}

interface ModalPortefeuilleProps {
  visible: boolean;
  onClose: () => void;
  userId: number;
  userName: string;
  onNavigateToHistory: () => void;
}

const API_BASE_URL = 'http://192.168.1.101:8000';

const ModalPortefeuille: React.FC<ModalPortefeuilleProps> = ({
  visible,
  onClose,
  userId,
  userName,
  onNavigateToHistory,
}) => {
  const [balance, setBalance] = useState<{ available: number; pending: number } | null>(null);
  const [withdrawalHistory, setWithdrawalHistory] = useState<WithdrawalHistory[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [showWithdrawalModal, setShowWithdrawalModal] = useState(false);

  useEffect(() => {
    if (visible) {
      chargerDonnees();
    }
  }, [visible]);

  const chargerDonnees = async () => {
    try {
      setLoading(true);
      await Promise.all([
        chargerSolde(),
        chargerHistoriqueRetraits(),
      ]);
    } catch (error) {
      console.error('❌ Erreur chargement données portefeuille:', error);
    } finally {
      setLoading(false);
    }
  };

  const chargerSolde = async () => {
    try {
      const token = localStorage.getItem('token');
      console.log('💰 Chargement solde...');
      
      const response = await fetch(`${API_BASE_URL}/api/v1/stripe/balance/`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      console.log('📥 Response status solde:', response.status);

      if (!response.ok) {
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
          const errorData = await response.json();
          throw new Error(errorData.error || errorData.detail || `Erreur ${response.status}`);
        } else {
          throw new Error(`Erreur ${response.status}: ${response.statusText}`);
        }
      }

      const solde = await response.json();
      console.log('✅ Solde reçu:', solde);
      
      setBalance({
        available: parseFloat(solde.available),
        pending: parseFloat(solde.pending),
      });
    } catch (error: any) {
      console.error('❌ Erreur chargement solde:', error);
      alert(error.message || 'Impossible de charger votre solde');
    }
  };

  const chargerHistoriqueRetraits = async () => {
    try {
      setLoadingHistory(true);
      const token = localStorage.getItem('token');
      console.log('📜 Chargement historique retraits...');
      
      const response = await fetch(`${API_BASE_URL}/api/v1/stripe/withdrawal-history/`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      console.log('📥 Response status retraits:', response.status);

      if (!response.ok) {
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
          const errorData = await response.json();
          throw new Error(errorData.error || errorData.detail || `Erreur ${response.status}`);
        } else {
          throw new Error(`Erreur ${response.status}: ${response.statusText}`);
        }
      }

      const history = await response.json();
      console.log('✅ Historique reçu:', history);
      
      setWithdrawalHistory(history);
    } catch (error: any) {
      console.error('❌ Erreur chargement historique:', error);
      // Ne pas alerter ici, juste logger l'erreur
    } finally {
      setLoadingHistory(false);
    }
  };

  const handleWithdrawalSuccess = () => {
    setShowWithdrawalModal(false);
    chargerDonnees();
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'paid':
      case 'approved':
        return <CheckCircle size={16} />;
      case 'pending':
        return <Clock size={16} />;
      case 'refused':
        return <XCircle size={16} />;
      default:
        return null;
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'paid':
        return '✓ Payé';
      case 'approved':
        return '✓ Approuvé';
      case 'pending':
        return '⏳ En attente';
      case 'refused':
        return '✗ Refusé';
      default:
        return status;
    }
  };

  if (!visible) return null;

  return (
    <>
      <div className="modal-portefeuille-overlay" onClick={onClose}>
        <div className="modal-portefeuille-content" onClick={(e) => e.stopPropagation()}>
          {/* Header */}
          <div className="modal-portefeuille-header">
            <h2 className="modal-portefeuille-title">
              <Wallet size={24} />
              Mon Portefeuille
            </h2>
            <button onClick={onClose} className="modal-portefeuille-close">
              <X size={28} />
            </button>
          </div>

          {loading ? (
            <div className="modal-portefeuille-loading">
              <div className="spinner-large"></div>
              <p>Chargement...</p>
            </div>
          ) : (
            <div className="modal-portefeuille-scroll">
              {/* Carte du solde */}
              <div className="portefeuille-balance-card">
                <div className="portefeuille-balance-container">
                  <div className="portefeuille-balance-item">
                    <span className="portefeuille-balance-label">Disponible</span>
                    <span className="portefeuille-balance-amount available">
                      {balance?.available?.toFixed(2) || '0.00'} €
                    </span>
                  </div>
                  <div className="portefeuille-balance-divider" />
                  <div className="portefeuille-balance-item">
                    <span className="portefeuille-balance-label">En attente</span>
                    <span className="portefeuille-balance-amount pending">
                      {balance?.pending?.toFixed(2) || '0.00'} €
                    </span>
                  </div>
                </div>

                {balance && balance.available > 0 && (
                  <button 
                    className="portefeuille-withdraw-button"
                    onClick={() => setShowWithdrawalModal(true)}
                  >
                    <TrendingUp size={20} />
                    <span>Demander un retrait</span>
                  </button>
                )}

                <p className="portefeuille-balance-info">
                  💡 Votre solde augmente à chaque paiement reçu. Demandez un retrait quand vous voulez !
                </p>
              </div>

              {/* Bouton historique des paiements */}
              <button
                className="portefeuille-history-button"
                onClick={onNavigateToHistory}
              >
                <Receipt size={20} />
                <span>Voir mes paiements reçus</span>
                <ChevronRight size={20} />
              </button>

              {/* Historique des retraits */}
              {withdrawalHistory.length > 0 && (
                <div className="portefeuille-withdrawal-history">
                  <h3 className="portefeuille-history-title">Derniers retraits</h3>
                  {loadingHistory ? (
                    <div className="spinner-small"></div>
                  ) : (
                    <div>
                      {withdrawalHistory.slice(0, 3).map((withdrawal) => (
                        <div key={withdrawal.payout_id} className="portefeuille-history-item">
                          <div className="portefeuille-history-info">
                            <span className="portefeuille-history-amount">{withdrawal.amount} €</span>
                            <span className="portefeuille-history-date">
                              {new Date(withdrawal.created_at).toLocaleDateString('fr-FR')}
                            </span>
                          </div>
                          <div className={`portefeuille-history-status status-${withdrawal.status}`}>
                            {getStatusIcon(withdrawal.status)}
                            <span>{getStatusText(withdrawal.status)}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* Bouton Fermer */}
              <button className="portefeuille-close-bottom-button" onClick={onClose}>
                Fermer
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Modal de demande de retrait (à implémenter) */}
      {showWithdrawalModal && (
        <div className="modal-overlay" onClick={() => setShowWithdrawalModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h3>Demande de retrait</h3>
            <p>Cette fonctionnalité sera bientôt disponible</p>
            <button onClick={() => setShowWithdrawalModal(false)}>Fermer</button>
          </div>
        </div>
      )}
    </>
  );
};

export default ModalPortefeuille;
