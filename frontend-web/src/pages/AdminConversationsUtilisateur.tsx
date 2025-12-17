import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { API_ENDPOINTS } from '../config/api';
import './AdminConversationsUtilisateur.css';

interface ConversationAPI {
  id: number;
  participant1: number;
  participant2: number;
  other_user: {
    id: number;
    username: string;
    first_name: string;
    last_name: string;
    profile_picture: string | null;
  };
  last_message: {
    content: string;
    created_at: string;
    sender_id: number;
  } | null;
  unread_count: number;
  created_at: string;
  updated_at: string;
}

const AdminConversationsUtilisateur: React.FC = () => {
  const navigate = useNavigate();
  const { userId, userName } = useParams<{ userId: string; userName: string }>();

  const [conversations, setConversations] = useState<ConversationAPI[]>([]);
  const [chargement, setChargement] = useState(true);

  useEffect(() => {
    chargerConversations();
  }, [userId]);

  const chargerConversations = async () => {
    try {
      const token = localStorage.getItem('userToken');

      if (!token) {
        console.log('Pas de token, utilisateur non connecté');
        setChargement(false);
        return;
      }

      const response = await fetch(`${API_ENDPOINTS.adminUserConversations(parseInt(userId!))}`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        console.log('Conversations chargées:', data.length);
        setConversations(data);
      } else {
        console.error('Erreur API:', response.status);
      }
    } catch (error) {
      console.error('Erreur chargement conversations:', error);
    } finally {
      setChargement(false);
    }
  };

  const ouvrirConversation = (conversation: ConversationAPI) => {
    navigate(`/admin/conversation/${conversation.id}`, {
      state: {
        otherUserId: conversation.other_user.id,
        otherUserName: `${conversation.other_user.first_name} ${conversation.other_user.last_name}`,
        otherUserPhoto: conversation.other_user.profile_picture,
        isAdminView: true,
      },
    });
  };

  const formaterHeure = (dateStr: string): string => {
    const date = new Date(dateStr);
    const maintenant = new Date();
    const diff = maintenant.getTime() - date.getTime();
    const heures = diff / (1000 * 60 * 60);

    if (heures < 24) {
      return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
    } else if (heures < 48) {
      return 'Hier';
    } else {
      return date.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' });
    }
  };

  return (
    <div className="admin-conversations-utilisateur-container">
      {/* Bannière admin */}
      <div className="admin-banner">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 2L3 7v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V7l-9-5zm0 18c-4.41 0-8-3.14-8-7V8.5l8-4.5 8 4.5V13c0 3.86-3.59 7-8 7zm-1-4h2v2h-2v-2zm0-8h2v6h-2V8z"/>
        </svg>
        <span>Mode Admin - Conversations de {userName}</span>
      </div>

      {/* En-tête */}
      <div className="header">
        <button className="back-button" onClick={() => navigate(-1)}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
            <path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/>
          </svg>
        </button>
        <div>
          <h1 className="header-title">Messages de {userName}</h1>
          <p className="header-subtitle">{conversations.length} conversations</p>
        </div>
      </div>

      {/* Barre de recherche */}
      <div className="search-bar">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
          <path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/>
        </svg>
        <span>Rechercher une conversation...</span>
      </div>

      {/* Liste des conversations */}
      {chargement ? (
        <div className="empty-state">
          <div className="loader"></div>
          <p>Chargement...</p>
        </div>
      ) : conversations.length > 0 ? (
        <div className="conversations-list">
          {conversations.map((conversation) => (
            <div
              key={conversation.id}
              className="conversation-card"
              onClick={() => ouvrirConversation(conversation)}
            >
              <div className="avatar-container">
                {conversation.other_user.profile_picture ? (
                  <img
                    src={conversation.other_user.profile_picture}
                    alt={conversation.other_user.first_name}
                    className="avatar"
                  />
                ) : (
                  <div className="avatar-placeholder">
                    <svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
                    </svg>
                  </div>
                )}
              </div>

              <div className="conversation-content">
                <div className="conversation-header">
                  <span className="prestataire-name">
                    {`${conversation.other_user.first_name} ${conversation.other_user.last_name}`.trim() || conversation.other_user.username}
                  </span>
                  {conversation.last_message && (
                    <span className="time">{formaterHeure(conversation.last_message.created_at)}</span>
                  )}
                </div>
                <div className="message-row">
                  <p className={`last-message ${conversation.unread_count > 0 ? 'unread' : ''}`}>
                    {conversation.last_message?.content || 'Aucun message'}
                  </p>
                  {conversation.unread_count > 0 && (
                    <span className="unread-badge">{conversation.unread_count}</span>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="empty-state">
          <svg width="80" height="80" viewBox="0 0 24 24" fill="currentColor">
            <path d="M20 2H4c-1.1 0-1.99.9-1.99 2L2 22l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-2 12H6v-2h12v2zm0-3H6V9h12v2zm0-3H6V6h12v2z"/>
          </svg>
          <h2>Aucun message</h2>
          <p>Cet utilisateur n'a pas encore de conversations</p>
        </div>
      )}
    </div>
  );
};

export default AdminConversationsUtilisateur;
