import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { MessageCircle, Search, Send, Check, CheckCheck, Loader2, Package, DollarSign, MapPin, BarChart3, Tag } from 'lucide-react';
import WebHeader from '../components/WebHeader';
import { API_ENDPOINTS, API_BASE_URL } from '../config/api';
import './Messages.css';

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

interface Message {
  id: number;
  sender: number;  // Le backend renvoie 'sender' et non 'sender_id'
  receiver_id?: number;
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

const Messages: React.FC = () => {
  const navigate = useNavigate();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const [conversations, setConversations] = useState<ConversationAPI[]>([]);
  const [chargement, setChargement] = useState(true);
  const [conversationSelectionnee, setConversationSelectionnee] = useState<ConversationAPI | null>(null);

  // État pour les messages
  const [messages, setMessages] = useState<Message[]>([]);
  const [nouveauMessage, setNouveauMessage] = useState('');
  const [chargementMessages, setChargementMessages] = useState(false);
  const [envoi, setEnvoi] = useState(false);
  const [currentUserId, setCurrentUserId] = useState<number | null>(null);

  // États pour le statut en ligne et typing
  const [isOtherUserOnline, setIsOtherUserOnline] = useState(false);
  const [isOtherUserTyping, setIsOtherUserTyping] = useState(false);
  const typingTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    chargerConversations();
    // Récupérer l'ID de l'utilisateur connecté
    const token = localStorage.getItem('token');
    if (token) {
      fetch(API_ENDPOINTS.profile, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      .then(res => res.json())
      .then(data => {
        const userId = typeof data.id === 'string' ? parseInt(data.id, 10) : data.id;
        setCurrentUserId(userId);
      })
      .catch(err => console.error('Erreur récupération user ID:', err));
    }
  }, []);

  useEffect(() => {
    if (conversationSelectionnee) {
      chargerMessages();
      const intervalId = setInterval(chargerMessages, 5000);
      return () => clearInterval(intervalId);
    }
  }, [conversationSelectionnee]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Heartbeat : envoyer le statut en ligne toutes les 10 secondes
  useEffect(() => {
    const heartbeat = async () => {
      const token = localStorage.getItem('token');
      if (!token) return;

      try {
        await fetch(API_ENDPOINTS.updateOnlineStatus, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        });
      } catch (error) {
        console.error('Erreur heartbeat:', error);
      }
    };

    // Envoyer immédiatement au chargement
    heartbeat();

    // Puis toutes les 10 secondes
    const intervalId = setInterval(heartbeat, 10000);

    return () => clearInterval(intervalId);
  }, []);

  // Récupérer le statut en ligne de l'autre utilisateur
  useEffect(() => {
    if (!conversationSelectionnee) return;

    const checkUserStatus = async () => {
      const token = localStorage.getItem('token');
      if (!token) return;

      try {
        const response = await fetch(API_ENDPOINTS.getUserStatus(conversationSelectionnee.other_user.id), {
          headers: {
            'Authorization': `Bearer ${token}`,
          },
        });

        if (response.ok) {
          const data = await response.json();
          setIsOtherUserOnline(data.is_online);
        }
      } catch (error) {
        console.error('Erreur récupération statut:', error);
      }
    };

    // Vérifier immédiatement
    checkUserStatus();

    // Puis toutes les 5 secondes
    const intervalId = setInterval(checkUserStatus, 5000);

    return () => clearInterval(intervalId);
  }, [conversationSelectionnee]);

  // Récupérer le statut "en train d'écrire"
  useEffect(() => {
    if (!conversationSelectionnee) return;

    const checkTypingStatus = async () => {
      const token = localStorage.getItem('token');
      if (!token) return;

      try {
        const response = await fetch(API_ENDPOINTS.getTypingStatus(conversationSelectionnee.id), {
          headers: {
            'Authorization': `Bearer ${token}`,
          },
        });

        if (response.ok) {
          const data = await response.json();
          setIsOtherUserTyping(data.typing_users.length > 0);
        }
      } catch (error) {
        console.error('Erreur récupération typing:', error);
      }
    };

    // Vérifier toutes les 1 seconde
    const intervalId = setInterval(checkTypingStatus, 1000);

    return () => clearInterval(intervalId);
  }, [conversationSelectionnee]);

  const chargerConversations = async () => {
    try {
      const token = localStorage.getItem('token');

      if (!token) {
        console.log('⚠️ Pas de token, utilisateur non connecté');
        setChargement(false);
        return;
      }

      console.log('📡 Chargement des conversations...');

      const response = await fetch(API_ENDPOINTS.conversations, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      console.log('📥 Statut:', response.status);

      if (response.ok) {
        const data = await response.json();
        console.log('✅ Conversations chargées:', data.length);

        // Charger les photos locales depuis localStorage
        const conversationsAvecPhotosLocales = data.map((conv: ConversationAPI) => {
          const photoLocale = localStorage.getItem(`profilePhoto_${conv.other_user.id}`);

          return {
            ...conv,
            other_user: {
              ...conv.other_user,
              profile_picture: photoLocale || conv.other_user.profile_picture,
            },
          };
        });

        // Trier les conversations par date du dernier message (plus récent en haut)
        const conversationsTriees = conversationsAvecPhotosLocales.sort((a: ConversationAPI, b: ConversationAPI) => {
          const dateA = a.last_message ? new Date(a.last_message.created_at).getTime() : 0;
          const dateB = b.last_message ? new Date(b.last_message.created_at).getTime() : 0;
          return dateB - dateA; // Ordre décroissant (plus récent en premier)
        });

        setConversations(conversationsTriees);
      } else {
        console.error('❌ Erreur API:', response.status);
      }
    } catch (error) {
      console.error('❌ Erreur chargement conversations:', error);
    } finally {
      setChargement(false);
    }
  };

  const chargerMessages = async () => {
    if (!conversationSelectionnee) return;

    try {
      setChargementMessages(true);
      const token = localStorage.getItem('token');
      if (!token) return;

      const response = await fetch(`${API_ENDPOINTS.conversationWithUser(conversationSelectionnee.other_user.id)}`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        setMessages(data.messages || []);
        if (data.current_user_id) {
          const userId = typeof data.current_user_id === 'string' ? parseInt(data.current_user_id, 10) : data.current_user_id;
          setCurrentUserId(userId);
        }
      }
    } catch (error) {
      console.error('❌ Erreur chargement messages:', error);
    } finally {
      setChargementMessages(false);
    }
  };

  const envoyerMessage = async () => {
    if (!nouveauMessage.trim() || !conversationSelectionnee || envoi) return;

    const messageContent = nouveauMessage.trim();

    // Vérifier si le message contient un numéro de téléphone
    if (detecterNumeroTelephone(messageContent)) {
      alert('❌ Numéro de téléphone détecté\n\nPour votre sécurité, l\'envoi de numéros de téléphone est interdit dans les conversations. Veuillez utiliser uniquement la messagerie de l\'application.');
      return;
    }

    // Vérifier si le message contient un email
    if (detecterEmail(messageContent)) {
      alert('❌ Email détecté\n\nPour votre sécurité, l\'envoi d\'adresses email est interdit dans les conversations. Veuillez utiliser uniquement la messagerie de l\'application.');
      return;
    }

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
          other_user_id: conversationSelectionnee.other_user.id,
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
          content: messageContent,
        }),
      });

      if (response.ok) {
        setNouveauMessage('');
        await chargerMessages();
        await chargerConversations(); // Recharger la liste pour mettre à jour le dernier message
      } else {
        alert('Erreur lors de l\'envoi du message');
      }
    } catch (error) {
      console.error('❌ Erreur envoi message:', error);
      alert('Erreur lors de l\'envoi du message');
    } finally {
      setEnvoi(false);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const detecterNumeroTelephone = (texte: string): boolean => {
    // Supprimer les espaces, points, tirets, slashes, parenthèses pour normaliser
    const texteNormalise = texte.replace(/[\s.\-/()\[\]]/g, '');

    // Pattern principal : 8 chiffres ou plus consécutifs
    // Cela capturera tous les numéros de téléphone du monde entier
    const patterns = [
      // 8 chiffres ou plus (minimum pour un numéro valide)
      /\d{8,}/,

      // Format avec + au début (international)
      /\+\d{8,}/,

      // Format avec 00 au début (international alternatif)
      /00\d{8,}/,
    ];

    // Vérifier dans le texte normalisé
    const detecte = patterns.some(pattern => pattern.test(texteNormalise));

    if (detecte) {
      console.log('⚠️ Numéro de téléphone détecté dans:', texte);
      console.log('   Texte normalisé:', texteNormalise);

      // Extraire le numéro détecté pour le log
      const match = texteNormalise.match(/\d{8,}/);
      if (match) {
        console.log('   Numéro extrait:', match[0]);
      }
    }

    return detecte;
  };

  const detecterEmail = (texte: string): boolean => {
    // Pattern pour détecter les emails avec différents formats
    const emailPatterns = [
      // Format standard : username@domain.com
      /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/,

      // Format avec espaces : user @ domain . com
      /[a-zA-Z0-9._%+-]+\s*@\s*[a-zA-Z0-9.-]+\s*\.\s*[a-zA-Z]{2,}/,

      // Détecter "arobase" ou "at" comme substitut du @
      /[a-zA-Z0-9._%+-]+\s*(arobase|at|à)\s*[a-zA-Z0-9.-]+\s*\.\s*[a-zA-Z]{2,}/i,

      // Détecter "point" comme substitut du .
      /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\s*(point|dot)\s*[a-zA-Z]{2,}/i,
    ];

    // Vérifier si le texte contient un email
    const detecte = emailPatterns.some(pattern => pattern.test(texte));

    if (detecte) {
      console.log('⚠️ Email détecté dans:', texte);
    }

    return detecte;
  };

  const formaterHeure = (dateStr: string): string => {
    const date = new Date(dateStr);
    const maintenant = new Date();
    const diff = maintenant.getTime() - date.getTime();
    const jours = Math.floor(diff / (1000 * 60 * 60 * 24));

    if (jours === 0) {
      return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
    } else if (jours === 1) {
      return 'Hier';
    } else if (jours < 7) {
      return `${jours}j`;
    } else {
      return date.toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit' });
    }
  };

  const formaterHeureMessage = (dateStr: string): string => {
    const date = new Date(dateStr);
    return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  };

  const getPhotoUrl = (photoPath: string | null): string => {
    if (!photoPath) return '';
    if (photoPath.startsWith('http')) return photoPath;
    return `${API_BASE_URL}${photoPath}`;
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      envoyerMessage();
    }
  };

  const handleTextChange = async (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setNouveauMessage(e.target.value);

    // Envoyer le statut "en train d'écrire"
    if (!conversationSelectionnee) return;

    const token = localStorage.getItem('token');
    if (!token) return;

    try {
      await fetch(API_ENDPOINTS.setTypingStatus, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          conversation_id: conversationSelectionnee.id,
          is_typing: e.target.value.length > 0,
        }),
      });
    } catch (error) {
      console.error('Erreur envoi statut typing:', error);
    }

    // Arrêter le statut "en train d'écrire" après 3 secondes d'inactivité
    if (typingTimeoutRef.current) {
      clearTimeout(typingTimeoutRef.current);
    }

    typingTimeoutRef.current = setTimeout(async () => {
      try {
        await fetch(API_ENDPOINTS.setTypingStatus, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            conversation_id: conversationSelectionnee.id,
            is_typing: false,
          }),
        });
      } catch (error) {
        console.error('Erreur arrêt statut typing:', error);
      }
    }, 3000);
  };

  const selectionnerConversation = (conversation: ConversationAPI) => {
    setConversationSelectionnee(conversation);
    setMessages([]);
  };

  return (
    <div className="page-with-header">
      <WebHeader />

      <main className="whatsapp-container">
        {/* PANNEAU GAUCHE - LISTE DES CONVERSATIONS */}
        <div className="conversations-panel">
          <div className="conversations-header">
            <h1 className="conversations-title">
              <MessageCircle size={24} style={{ display: 'inline-block', marginRight: '8px', verticalAlign: 'middle' }} />
              Messages
            </h1>
          </div>

          <div className="conversations-list-container">
            {chargement ? (
              <div className="loading-state">
                <div className="spinner"></div>
                <p>Chargement...</p>
              </div>
            ) : conversations.length === 0 ? (
              <div className="empty-state-conversations">
                <MessageCircle size={80} strokeWidth={1.5} />
                <p>Aucune conversation</p>
                <button className="btn-start-chat" onClick={() => navigate('/recherche')}>
                  Rechercher un prestataire
                </button>
              </div>
            ) : (
              <div className="conversations-list">
                {conversations.map((conversation) => (
                  <div
                    key={conversation.id}
                    className={`conversation-item ${conversationSelectionnee?.id === conversation.id ? 'active' : ''}`}
                    onClick={() => selectionnerConversation(conversation)}
                  >
                    <div className="conversation-avatar">
                      {conversation.other_user.profile_picture ? (
                        <img
                          src={getPhotoUrl(conversation.other_user.profile_picture)}
                          alt={`${conversation.other_user.first_name}`}
                          className="avatar-img"
                        />
                      ) : (
                        <div className="avatar-placeholder">
                          <span>
                            {conversation.other_user.first_name.charAt(0).toUpperCase()}
                            {conversation.other_user.last_name.charAt(0).toUpperCase()}
                          </span>
                        </div>
                      )}
                      {conversation.unread_count > 0 && (
                        <div className="unread-badge">{conversation.unread_count}</div>
                      )}
                    </div>

                    <div className="conversation-content">
                      <div className="conversation-header-row">
                        <h3 className="conversation-name">
                          {conversation.other_user.first_name} {conversation.other_user.last_name}
                        </h3>
                        {conversation.last_message && (
                          <span className="conversation-time">
                            {formaterHeure(conversation.last_message.created_at)}
                          </span>
                        )}
                      </div>
                      <p className={`conversation-preview ${conversation.unread_count > 0 ? 'unread' : ''}`}>
                        {conversation.last_message?.content || 'Nouvelle conversation'}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* PANNEAU DROIT - CONVERSATION */}
        <div className="chat-panel">
          {conversationSelectionnee ? (
            <>
              {/* Header du chat */}
              <div className="chat-header">
                <div className="chat-header-info">
                  {conversationSelectionnee.other_user.profile_picture ? (
                    <img
                      src={getPhotoUrl(conversationSelectionnee.other_user.profile_picture)}
                      alt={conversationSelectionnee.other_user.first_name}
                      className="chat-avatar"
                    />
                  ) : (
                    <div className="chat-avatar-placeholder">
                      <span>
                        {conversationSelectionnee.other_user.first_name.charAt(0).toUpperCase()}
                        {conversationSelectionnee.other_user.last_name.charAt(0).toUpperCase()}
                      </span>
                    </div>
                  )}
                  <div>
                    <h2 className="chat-name">
                      {conversationSelectionnee.other_user.first_name} {conversationSelectionnee.other_user.last_name}
                    </h2>
                    {isOtherUserTyping ? (
                      <p className="chat-status" style={{ color: '#00BFFF' }}>
                        En train d'écrire...
                      </p>
                    ) : isOtherUserOnline ? (
                      <p className="chat-status online">
                        En ligne
                      </p>
                    ) : (
                      <p className="chat-status">
                        Hors ligne
                      </p>
                    )}
                  </div>
                </div>
              </div>

              {/* Messages */}
              <div className="chat-messages">
                {chargementMessages && messages.length === 0 ? (
                  <div className="loading-state">
                    <Loader2 size={40} className="spinner-icon" />
                    <p>Chargement des messages...</p>
                  </div>
                ) : messages.length > 0 ? (
                  <div className="messages-list">
                    {messages.map((message) => {
                      const estMonMessage = currentUserId !== null && message.sender === currentUserId;
                      const estMessageProduit = message.product_info !== undefined && message.product_info !== null;

                      const peutPayer = estMessageProduit &&
                                        currentUserId !== null &&
                                        message.product_info?.user_id !== currentUserId;

                      return (
                        <div
                          key={message.id}
                          className={`message-item ${estMonMessage ? 'sent' : 'received'}`}
                        >
                          <div className="message-bubble">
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

                            <p className="message-content">{message.content}</p>

                            {estMessageProduit && message.product_info && (
                              <div className="product-info">
                                <div className="product-detail">
                                  <span className="product-label"><Package size={14} style={{ marginRight: '4px', verticalAlign: 'middle' }} />Produit:</span>
                                  <span className="product-value">{message.product_info.nom}</span>
                                </div>
                                <div className="product-detail">
                                  <span className="product-label"><DollarSign size={14} style={{ marginRight: '4px', verticalAlign: 'middle' }} />Prix:</span>
                                  <span className="product-value">{message.product_info.prix} €</span>
                                </div>
                                <div className="product-detail">
                                  <span className="product-label"><BarChart3 size={14} style={{ marginRight: '4px', verticalAlign: 'middle' }} />Stock:</span>
                                  <span className="product-value">{message.product_info.stock}</span>
                                </div>
                                <div className="product-detail">
                                  <span className="product-label"><MapPin size={14} style={{ marginRight: '4px', verticalAlign: 'middle' }} />Pays:</span>
                                  <span className="product-value">{message.product_info.pays}</span>
                                </div>
                                <div className="product-detail">
                                  <span className="product-label"><Tag size={14} style={{ marginRight: '4px', verticalAlign: 'middle' }} />Catégorie:</span>
                                  <span className="product-value">{message.product_info.categorie}</span>
                                </div>

                                {peutPayer && (
                                  <button
                                    className="payment-button"
                                    onClick={() => {
                                      console.log('Paiement produit:', message.product_info);
                                      alert(`Fonctionnalité de paiement pour ${message.product_info?.nom} - ${message.product_info?.prix}€`);
                                    }}
                                  >
                                    <DollarSign size={20} />
                                    Payer {message.product_info.prix}€
                                  </button>
                                )}
                              </div>
                            )}

                            <div className="message-footer">
                              <span className="message-time">{formaterHeureMessage(message.created_at)}</span>
                              {estMonMessage && (
                                <CheckCheck size={16} className="check-icon" />
                              )}
                            </div>
                          </div>
                        </div>
                      );
                    })}
                    <div ref={messagesEndRef} />
                  </div>
                ) : (
                  <div className="empty-state-chat">
                    <MessageCircle size={80} strokeWidth={1.5} />
                    <p>Aucun message<br/>Commencez la conversation</p>
                  </div>
                )}
              </div>

              {/* Zone de saisie */}
              <div className="chat-input-container">
                <div className="text-input-wrapper">
                  <textarea
                    className="chat-text-input"
                    value={nouveauMessage}
                    onChange={handleTextChange}
                    onKeyDown={handleKeyDown}
                    placeholder="Écrivez votre message..."
                    disabled={envoi}
                    rows={1}
                  />
                </div>
                <button
                  className="chat-send-button"
                  onClick={envoyerMessage}
                  disabled={!nouveauMessage.trim() || envoi}
                >
                  {envoi ? (
                    <Loader2 size={22} className="spinner-icon" />
                  ) : (
                    <Send size={22} />
                  )}
                </button>
              </div>
            </>
          ) : (
            <div className="empty-state-select">
              <svg width="120" height="120" viewBox="0 0 24 24" fill="currentColor">
                <path d="M20 2H4c-1.1 0-1.99.9-1.99 2L2 22l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-2 12H6v-2h12v2zm0-3H6V9h12v2zm0-3H6V6h12v2z"/>
              </svg>
              <h2>Sélectionnez une conversation</h2>
              <p>Choisissez une conversation dans la liste pour commencer à discuter</p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
};

export default Messages;
