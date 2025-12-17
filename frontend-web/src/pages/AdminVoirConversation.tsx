import React, { useState, useEffect, useRef } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { API_ENDPOINTS } from '../config/api';
import './AdminVoirConversation.css';

interface Message {
  id: number;
  sender_id: number;
  receiver_id: number;
  content: string;
  created_at: string;
  is_read: boolean;
}

const AdminVoirConversation: React.FC = () => {
  const navigate = useNavigate();
  const { conversationId } = useParams<{ conversationId: string }>();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const [messages, setMessages] = useState<Message[]>([]);
  const [chargement, setChargement] = useState(true);
  const [otherUserName, setOtherUserName] = useState('');
  const [currentUserId, setCurrentUserId] = useState<number | null>(null);

  useEffect(() => {
    chargerMessages();
    const intervalId = setInterval(chargerMessages, 5000);
    return () => clearInterval(intervalId);
  }, [conversationId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const chargerMessages = async () => {
    try {
      const token = localStorage.getItem('userToken');
      if (!token) return;

      const response = await fetch(`${API_ENDPOINTS.conversation(parseInt(conversationId!))}`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        setMessages(data.messages || []);
        if (data.other_user) {
          setOtherUserName(`${data.other_user.first_name} ${data.other_user.last_name}`);
        }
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

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const formaterHeure = (dateStr: string): string => {
    const date = new Date(dateStr);
    return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="admin-voir-conversation-container">
      {/* Bannière admin */}
      <div className="admin-banner">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 2L3 7v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V7l-9-5zm0 18c-4.41 0-8-3.14-8-7V8.5l8-4.5 8 4.5V13c0 3.86-3.59 7-8 7zm-1-4h2v2h-2v-2zm0-8h2v6h-2V8z"/>
        </svg>
        <span>Mode Admin - Lecture seule</span>
      </div>

      {/* En-tête */}
      <div className="header">
        <button className="back-button" onClick={() => navigate(-1)}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
            <path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/>
          </svg>
        </button>
        <h1 className="header-title">{otherUserName || 'Conversation'}</h1>
        <div style={{ width: '24px' }}></div>
      </div>

      {/* Messages */}
      <div className="messages-container">
        {chargement ? (
          <div className="empty-state">
            <div className="loader"></div>
            <p>Chargement des messages...</p>
          </div>
        ) : messages.length > 0 ? (
          <>
            {messages.map((message) => {
              const estMonMessage = message.sender_id === currentUserId;
              return (
                <div
                  key={message.id}
                  className={`message ${estMonMessage ? 'sent' : 'received'}`}
                >
                  <div className="message-bubble">
                    <p className="message-text">{message.content}</p>
                    <span className="message-time">{formaterHeure(message.created_at)}</span>
                  </div>
                </div>
              );
            })}
            <div ref={messagesEndRef} />
          </>
        ) : (
          <div className="empty-state">
            <svg width="80" height="80" viewBox="0 0 24 24" fill="currentColor">
              <path d="M20 2H4c-1.1 0-1.99.9-1.99 2L2 22l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-2 12H6v-2h12v2zm0-3H6V9h12v2zm0-3H6V6h12v2z"/>
            </svg>
            <h2>Aucun message</h2>
            <p>La conversation est vide</p>
          </div>
        )}
      </div>

      {/* Note admin */}
      <div className="admin-note">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/>
        </svg>
        <span>Vous consultez cette conversation en mode lecture seule</span>
      </div>
    </div>
  );
};

export default AdminVoirConversation;
