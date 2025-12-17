import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_BASE_URL } from '../config/api';
import WebHeader from '../components/WebHeader';
import './Boutique.css';

interface Produit {
  id: number;
  nom: string;
  prix: string;
  pays: string;
  stock: number;
  categorie: string;
  photo: string;
  user_info: {
    id: number;
    username: string;
    first_name: string;
    last_name: string;
    profile_picture: string | null;
  };
  created_at: string;
}

const CATEGORIES = [
  'Tout',
  'Mode et accessoires',
  'Électronique et tech',
  'Maison et déco',
  'Beauté et soins',
  'Santé et bien-être',
  'Enfant et bébé',
  'Alimentation et boisson',
  'Livre et éducation',
  'Divertissement',
];

const Boutique: React.FC = () => {
  const navigate = useNavigate();

  const [produits, setProduits] = useState<Produit[]>([]);
  const [chargement, setChargement] = useState(true);
  const [rafraichissement, setRafraichissement] = useState(false);
  const [categorieSelectionnee, setCategorieSelectionnee] = useState('Tout');
  const [afficherMesProduits, setAfficherMesProduits] = useState(false);
  const [userId, setUserId] = useState<number | null>(null);
  const [modalAccesVisible, setModalAccesVisible] = useState(false);
  const [infoAcces, setInfoAcces] = useState<any>(null);

  useEffect(() => {
    chargerUtilisateur();
    chargerProduits();
  }, [afficherMesProduits]);

  const chargerUtilisateur = async () => {
    try {
      const token = localStorage.getItem('token');
      if (token) {
        const response = await fetch(`${API_BASE_URL}/api/v1/auth/profile/`, {
          headers: {
            'Authorization': `Bearer ${token}`,
          },
        });

        if (response.ok) {
          const userData = await response.json();
          setUserId(userData.id);
        }
      }
    } catch (error) {
      console.error('Erreur chargement utilisateur:', error);
    }
  };

  const verifierAccesBoutique = async () => {
    try {
      const token = localStorage.getItem('token');
      
      if (!token) {
        alert('Connexion requise. Veuillez vous connecter pour publier des produits');
        navigate('/login');
        return;
      }

      const response = await fetch(`${API_BASE_URL}/api/v1/auth/boutique/check-access/`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      const data = await response.json();
      setInfoAcces(data);

      if (data.has_access) {
        setModalAccesVisible(true);
      } else {
        navigate('/paiement-boutique');
      }
    } catch (error) {
      console.error('Erreur vérification accès:', error);
      alert('Impossible de vérifier l\'accès à la boutique');
    }
  };

  const continuerVersPublication = () => {
    setModalAccesVisible(false);
    navigate('/ma-boutique');
  };

  const chargerProduits = async () => {
    try {
      const token = localStorage.getItem('token');

      if (!token && afficherMesProduits) {
        setChargement(false);
        return;
      }

      let url = '';
      const headers: any = {
        'Content-Type': 'application/json',
      };

      if (afficherMesProduits) {
        url = `${API_BASE_URL}/api/v1/auth/products/my/`;
        headers['Authorization'] = `Bearer ${token}`;
      } else {
        url = `${API_BASE_URL}/api/v1/auth/products/`;
      }

      const response = await fetch(url, { headers });

      if (response.ok) {
        const data = await response.json();
        setProduits(data);
      } else {
        console.error('Erreur API:', response.status);
      }
    } catch (error) {
      console.error('Erreur chargement produits:', error);
    } finally {
      setChargement(false);
      setRafraichissement(false);
    }
  };

  const onRefresh = () => {
    setRafraichissement(true);
    chargerProduits();
  };

  const contacterVendeur = async (produit: Produit) => {
    if (produit.user_info.id === userId) {
      alert('C\'est votre propre produit');
      return;
    }

    try {
      const token = localStorage.getItem('token');

      if (!token) {
        alert('Vous devez être connecté');
        navigate('/login');
        return;
      }

      const conversationResponse = await fetch(`${API_BASE_URL}/api/v1/auth/conversations/`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          other_user_id: produit.user_info.id,
        }),
      });

      if (!conversationResponse.ok) {
        throw new Error('Erreur lors de la création de la conversation');
      }

      const conversationData = await conversationResponse.json();
      const conversationId = conversationData.id;

      const messageContent = `Je suis intéressé par ce produit :\n\n📦 ${produit.nom}\n💰 Prix : ${produit.prix} €\n📍 Pays : ${produit.pays}\n📊 Stock : ${produit.stock}\n🏷️ Catégorie : ${produit.categorie}`;

      await fetch(`${API_BASE_URL}/api/v1/auth/conversations/${conversationId}/messages/`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content: messageContent,
          image_url: produit.photo,
          product_id: produit.id,
        }),
      });

      navigate(`/conversation/${produit.user_info.id}`);

    } catch (error) {
      console.error('Erreur:', error);
      alert('Impossible de contacter le vendeur');
    }
  };

  const produitsAfficher = produits.filter(p =>
    categorieSelectionnee === 'Tout' || p.categorie === categorieSelectionnee
  );

  return (
    <div className="page-with-header">
      <WebHeader />
      <main className="main-content-boutique">
        {/* Hero Section */}
        <div className="boutique-hero">
          <h1>Boutique 🛍️</h1>
          <p>{produitsAfficher.length} produit{produitsAfficher.length > 1 ? 's' : ''} disponible{produitsAfficher.length > 1 ? 's' : ''}</p>
        </div>

        <div className="boutique-container">
          {/* Header avec bouton publier */}
          <div className="boutique-header-web">
            <div className="toggle-buttons-web">
              <button
                className={`toggle-btn-web ${!afficherMesProduits ? 'active' : ''}`}
                onClick={() => setAfficherMesProduits(false)}
              >
                Tous les produits
              </button>
              <button
                className={`toggle-btn-web ${afficherMesProduits ? 'active' : ''}`}
                onClick={() => setAfficherMesProduits(true)}
              >
                Mes produits
              </button>
            </div>
            
            <button className="btn-publier-web" onClick={verifierAccesBoutique}>
              ➕ Publier un produit
            </button>
          </div>

          {/* Filtres catégories */}
          <div className="categories-filter-web">
            {CATEGORIES.map((cat, index) => (
              <button
                key={index}
                className={`category-chip-web ${categorieSelectionnee === cat ? 'active' : ''}`}
                onClick={() => setCategorieSelectionnee(cat)}
              >
                {cat}
              </button>
            ))}
          </div>

          {/* Grille de produits */}
          {chargement ? (
            <div className="loading-container-web">
              <div className="spinner-web"></div>
              <p>Chargement des produits...</p>
            </div>
          ) : produitsAfficher.length > 0 ? (
            <div className="produits-grid-web">
              {produitsAfficher.map((produit) => (
                <div key={produit.id} className="produit-card-web">
                  <div className="produit-image-container-web">
                    <img src={produit.photo} alt={produit.nom} className="produit-image-web" />
                  </div>
                  <div className="produit-info-web">
                    <h3 className="produit-nom-web">{produit.nom}</h3>
                    <p className="produit-prix-web">{produit.prix} €</p>
                    <div className="produit-details-web">
                      <span className="produit-stock-web">📦 Stock: {produit.stock}</span>
                      <span className="produit-pays-web">📍 {produit.pays}</span>
                    </div>
                    <p className="produit-categorie-web">🏷️ {produit.categorie}</p>
                    
                    {/* Info vendeur */}
                    <div className="vendeur-info-web">
                      {produit.user_info.profile_picture ? (
                        <img 
                          src={produit.user_info.profile_picture} 
                          alt={produit.user_info.first_name}
                          className="vendeur-avatar-web"
                        />
                      ) : (
                        <div className="vendeur-avatar-placeholder-web">👤</div>
                      )}
                      <span className="vendeur-nom-web">
                        {produit.user_info.first_name} {produit.user_info.last_name}
                      </span>
                    </div>

                    {/* Bouton intéressé */}
                    {produit.user_info.id !== userId && (
                      <button
                        className="btn-interesse-web"
                        onClick={() => contacterVendeur(produit)}
                      >
                        💬 Intéressé
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty-state-web">
              <div className="empty-icon-web">🛒</div>
              <h2>Aucun produit</h2>
              <p>
                {afficherMesProduits
                  ? 'Vous n\'avez pas encore de produits'
                  : 'Aucun produit disponible pour le moment'}
              </p>
              {afficherMesProduits && (
                <button className="btn-ajouter-web" onClick={verifierAccesBoutique}>
                  ➕ Ajouter un produit
                </button>
              )}
            </div>
          )}
        </div>

        {/* Modal d'information sur l'accès */}
        {modalAccesVisible && (
          <div className="modal-overlay-web" onClick={() => setModalAccesVisible(false)}>
            <div className="modal-content-acces-web" onClick={(e) => e.stopPropagation()}>
              <div className="modal-header-acces-web">
                <div className="modal-icon-acces-web">
                  {infoAcces?.access_type === 'trial' ? '⏰' : '✅'}
                </div>
                <h2>
                  {infoAcces?.access_type === 'trial' ? '🎉 Période d\'essai active' : '✅ Abonnement actif'}
                </h2>
              </div>

              <div className="modal-body-acces-web">
                <p className="modal-message-web">{infoAcces?.message}</p>
                
                <div className="jours-restants-web">
                  <span className="jours-label-web">Jours restants</span>
                  <div className="jours-badge-web">
                    <span className="jours-nombre-web">{infoAcces?.days_remaining}</span>
                    <span className="jours-texte-web">
                      {infoAcces?.days_remaining > 1 ? 'jours' : 'jour'}
                    </span>
                  </div>
                </div>

                {infoAcces?.access_type === 'trial' && (
                  <div className="info-box-web">
                    <span className="info-icon-web">ℹ️</span>
                    <p>Après l'essai, payez 1$ pour 30 jours d'accès</p>
                  </div>
                )}
              </div>

              <div className="modal-footer-acces-web">
                <button className="btn-continuer-web" onClick={continuerVersPublication}>
                  Continuer vers la publication →
                </button>
                <button className="btn-fermer-web" onClick={() => setModalAccesVisible(false)}>
                  Fermer
                </button>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
};

export default Boutique;
