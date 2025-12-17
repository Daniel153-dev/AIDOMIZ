import React, { useState, useEffect, useRef } from 'react';
import { useNavigate, useLocation, useParams } from 'react-router-dom';
import { API_ENDPOINTS, API_BASE_URL } from '../config/api';
import './Conversation.css';

interface Message {
  id: number;
  sender_id: number;
  receiver_id: number;
  content: string;
  created_at: string;
  is_read: boolean;
  image_url?: string | null;
  product_info?: {
    id: number;
    nom: string;
    prix: string;
    pays: string;
    stock: number;
    categorie: string;
    user_id: number;
  } | null;
}

const Conversation: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { userId } = useParams<{ userId: string }>();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Récupérer les infos depuis location.state ou définir des valeurs par défaut
  const { otherUserName: stateUserName, otherUserPhoto: stateUserPhoto, isAdminView } = location.state || {};
  
  const otherUserId = userId ? parseInt(userId) : null;
  const [otherUserName, setOtherUserName] = useState<string>(stateUserName || 'Utilisateur');
  const [otherUserPhoto, setOtherUserPhoto] = useState<string | null>(stateUserPhoto || null);

  const [messages, setMessages] = useState<Message[]>([]);
  const [nouveauMessage, setNouveauMessage] = useState('');
  const [chargement, setChargement] = useState(true);
  const [envoi, setEnvoi] = useState(false);
  const [currentUserId, setCurrentUserId] = useState<number | null>(null);

  useEffect(() => {
    if (otherUserId) {
      // Si pas de nom ou photo dans le state, récupérer du backend
      if (!stateUserName || !stateUserPhoto) {
        recupererInfosUtilisateur();
      }
      chargerMessages();
      const intervalId = setInterval(chargerMessages, 5000);
      return () => clearInterval(intervalId);
    }
  }, [otherUserId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const recupererInfosUtilisateur = async () => {
    try {
      const token = localStorage.getItem('token');
      if (!token || !otherUserId) return;

      // Récupérer les infos depuis la conversation
      const response = await fetch(`${API_ENDPOINTS.conversationWithUser(otherUserId)}`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        if (data.other_user) {
          setOtherUserName(data.other_user.name || 'Utilisateur');
          if (data.other_user.photo) {
            // Construire l'URL complète si nécessaire
            const photoUrl = data.other_user.photo.startsWith('http') 
              ? data.other_user.photo 
              : `${API_BASE_URL}${data.other_user.photo}`;
            setOtherUserPhoto(photoUrl);
          }
        }
      }
    } catch (error) {
      console.error('Erreur récupération infos utilisateur:', error);
    }
  };

  const chargerMessages = async () => {
    try {
      const token = localStorage.getItem('userToken');
      if (!token || !otherUserId) return;

      const response = await fetch(`${API_ENDPOINTS.conversationWithUser(otherUserId)}`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        console.log('Messages reçus:', data.messages); // Debug pour voir les données
        setMessages(data.messages || []);
        if (data.current_user_id) {
          setCurrentUserId(data.current_user_id);
        }
      }
    } catch (error) {
      console.error('Erreur chargement messages:', error);
    } finally {
      setChargement(false);
    }
  };

  const envoyerMessage = async () => {
    if (!nouveauMessage.trim() || !otherUserId || envoi || isAdminView) return;

    setEnvoi(true);

    try {
      const token = localStorage.getItem('token');
      if (!token) return;

      // D'abord, créer ou récupérer la conversation
      const conversationResponse = await fetch(`${API_ENDPOINTS.conversations}`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          other_user_id: otherUserId,
        }),
      });

      if (!conversationResponse.ok) {
        alert('Erreur lors de la création de la conversation');
        return;
      }

      const conversationData = await conversationResponse.json();
      const conversationId = conversationData.id;

      // Ensuite, envoyer le message
      const response = await fetch(`${API_ENDPOINTS.conversations}${conversationId}/messages/`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content: nouveauMessage,
        }),
      });

      if (response.ok) {
        setNouveauMessage('');
        await chargerMessages();
      } else {
        alert('Erreur lors de l\'envoi du message');
      }
    } catch (error) {
      console.error('Erreur envoi message:', error);
      alert('Erreur lors de l\'envoi du message');
    } finally {
      setEnvoi(false);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const formaterHeure = (dateStr: string): string => {
    const date = new Date(dateStr);
    return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      envoyerMessage();
    }
  };

  return (
    <div className="conversation-page">
      {/* Bannière admin si mode admin */}
      {isAdminView && (
        <div className="admin-banner">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2L3 7v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V7l-9-5zm0 18c-4.41 0-8-3.14-8-7V8.5l8-4.5 8 4.5V13c0 3.86-3.59 7-8 7zm-1-4h2v2h-2v-2zm0-8h2v6h-2V8z"/>
          </svg>
          <span className="admin-banner-text">Mode Admin - Lecture seule</span>
        </div>
      )}

      {/* En-tête */}
      <div className="conversation-header">
        <button className="back-button" onClick={() => navigate(-1)}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
            <path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/>
          </svg>
        </button>
        <div className="header-info">
          {otherUserPhoto ? (
            <img src={otherUserPhoto} alt={otherUserName} className="avatar" />
          ) : (
            <div className="avatar-placeholder">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
              </svg>
            </div>
          )}
          <div>
            <h1 className="header-title">{otherUserName || 'Conversation'}</h1>
            <p className="header-subtitle">Messagerie</p>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="conversation-content">
        {chargement ? (
          <div className="loading-container">
            <div className="spinner"></div>
            <p className="loading-text">Chargement des messages...</p>
          </div>
        ) : messages.length > 0 ? (
          <div className="messages-list">
            {messages.map((message) => {
              const estMonMessage = message.sender_id === currentUserId;
              const estMessageProduit = message.product_info !== undefined && message.product_info !== null;
              
              // Logique pour savoir si l'utilisateur peut payer ce produit
              const peutPayer = estMessageProduit && 
                                currentUserId !== null && 
                                message.product_info?.user_id !== currentUserId && 
                                !isAdminView;
              
              return (
                <div
                  key={message.id}
                  className={`message-item ${estMonMessage ? 'sent' : 'received'}`}
                >
                  <div className="message-bubble">
                    {/* Image du produit */}
                    {message.image_url && (
                      <img 
                        src={message.image_url} 
                        alt="Produit" 
                        className="message-image"
                        onError={(e) => {
                          console.error('Erreur chargement image:', message.image_url);
                          e.currentTarget.style.display = 'none';
                        }}
                      />
                    )}
                    
                    {/* Contenu du message */}
                    <p className="message-content">{message.content}</p>
                    
                    {/* Informations produit si disponibles */}
                    {estMessageProduit && message.product_info && (
                      <div style={{ 
                        marginTop: '12px', 
                        paddingTop: '12px', 
                        borderTop: '1px solid rgba(255,255,255,0.1)',
                        fontSize: '13px'
                      }}>
                        <div style={{ marginBottom: '6px' }}>
                          <span style={{ opacity: 0.7 }}>📦 Produit:</span>{' '}
                          <span style={{ fontWeight: 600 }}>{message.product_info.nom}</span>
                        </div>
                        <div style={{ marginBottom: '6px' }}>
                          <span style={{ opacity: 0.7 }}>💰 Prix:</span>{' '}
                          <span style={{ fontWeight: 600 }}>{message.product_info.prix} €</span>
                        </div>
                        <div style={{ marginBottom: '6px' }}>
                          <span style={{ opacity: 0.7 }}>📊 Stock:</span>{' '}
                          <span>{message.product_info.stock}</span>
                        </div>
                        <div style={{ marginBottom: '6px' }}>
                          <span style={{ opacity: 0.7 }}>📍 Pays:</span>{' '}
                          <span>{message.product_info.pays}</span>
                        </div>
                        <div style={{ marginBottom: '8px' }}>
                          <span style={{ opacity: 0.7 }}>🏷️ Catégorie:</span>{' '}
                          <span>{message.product_info.categorie}</span>
                        </div>
                        
                        {/* Bouton de paiement - comme dans la version mobile */}
                        {peutPayer && (
                          <button 
                            style={{
                              width: '100%',
                              padding: '12px 16px',
                              background: 'linear-gradient(135deg, #10B981 0%, #059669 100%)',
                              border: '2px solid rgba(255,255,255,0.2)',
                              borderRadius: '12px',
                              color: '#FFFFFF',
                              fontWeight: 700,
                              fontSize: '15px',
                              cursor: 'pointer',
                              marginTop: '8px',
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'center',
                              gap: '8px',
                              boxShadow: '0 4px 12px rgba(16, 185, 129, 0.3)',
                              transition: 'all 0.3s ease'
                            }}
                            onClick={() => {
                              console.log('Paiement produit:', message.product_info);
                              alert(`Fonctionnalité de paiement pour ${message.product_info?.nom} - ${message.product_info?.prix}€`);
                              // TODO: Implémenter la logique de paiement Stripe
                            }}
                            onMouseOver={(e) => {
                              e.currentTarget.style.transform = 'translateY(-2px)';
                              e.currentTarget.style.boxShadow = '0 6px 16px rgba(16, 185, 129, 0.5)';
                            }}
                            onMouseOut={(e) => {
                              e.currentTarget.style.transform = 'translateY(0)';
                              e.currentTarget.style.boxShadow = '0 4px 12px rgba(16, 185, 129, 0.3)';
                            }}
                          >
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                              <path d="M20 4H4c-1.11 0-1.99.89-1.99 2L2 18c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V6c0-1.11-.89-2-2-2zm0 14H4v-6h16v6zm0-10H4V6h16v2z"/>
                            </svg>
                            Payer {message.product_info.prix}€
                          </button>
                        )}
                      </div>
                    )}
                    
                    <div className="message-footer">
                      <span className="message-time">{formaterHeure(message.created_at)}</span>
                      {estMonMessage && (
                        <svg className="check-icon" viewBox="0 0 24 24" fill="currentColor">
                          <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41L9 16.17z"/>
                        </svg>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
            <div ref={messagesEndRef} />
          </div>
        ) : (
          <div className="empty-state">
            <svg width="80" height="80" viewBox="0 0 24 24" fill="currentColor">
              <path d="M20 2H4c-1.1 0-1.99.9-1.99 2L2 22l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-2 12H6v-2h12v2zm0-3H6V9h12v2zm0-3H6V6h12v2z"/>
            </svg>
            <p className="empty-state-text">Aucun message<br/>Commencez la conversation</p>
          </div>
        )}
      </div>

      {/* Zone de saisie */}
      {!isAdminView && (
        <div className="input-container">
          <div className="text-input-container">
            <textarea
              className="text-input"
              value={nouveauMessage}
              onChange={(e) => setNouveauMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Écrivez votre message..."
              disabled={envoi}
              rows={1}
            />
          </div>
          <button
            className="send-button"
            onClick={envoyerMessage}
            disabled={!nouveauMessage.trim() || envoi}
          >
            {envoi ? (
              <div className="spinner" style={{ width: '20px', height: '20px', borderWidth: '2px', margin: 0 }}></div>
            ) : (
              <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor">
                <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
              </svg>
            )}
          </button>
        </div>
      )}
    </div>
  );
};

export default Conversation;
