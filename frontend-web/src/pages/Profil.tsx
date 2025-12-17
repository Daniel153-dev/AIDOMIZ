import React, { useState, useEffect } from 'react';
import { useNavigate, Link, useLocation } from 'react-router-dom';
import { Search, Store, MessageCircle, Users } from 'lucide-react';
import './Profil.css';
import { API_ENDPOINTS } from '../config/api';
import GalleryModal from '../components/GalleryModal';
import ModalPortefeuille from '../components/ModalPortefeuille';

interface User {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
  phone_number?: string;
  user_type: 'client' | 'provider' | 'admin';
  profile_picture?: string;
  is_staff?: boolean;
  categories?: Array<{ id: number; nom: string; }>;
}

const Profil: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploadingPhoto, setUploadingPhoto] = useState(false);
  const [photoPreview, setPhotoPreview] = useState<string | null>(null);
  const [showGalleryModal, setShowGalleryModal] = useState(false);
  const [showPortefeuilleModal, setShowPortefeuilleModal] = useState(false);

  useEffect(() => {
    loadUserProfile();
  }, []);

  const loadUserProfile = async () => {
    try {
      const token = localStorage.getItem('token');
      if (!token) {
        navigate('/');
        return;
      }

      const response = await fetch(API_ENDPOINTS.profile, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setUser(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handlePhotoChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    // Validation du fichier
    if (!file.type.startsWith('image/')) {
      alert('Veuillez sélectionner une image');
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      alert('La taille de l\'image ne doit pas dépasser 5 MB');
      return;
    }

    // Prévisualisation
    const reader = new FileReader();
    reader.onloadend = () => {
      setPhotoPreview(reader.result as string);
    };
    reader.readAsDataURL(file);

    // Upload
    setUploadingPhoto(true);

    try {
      const token = localStorage.getItem('token');
      const formData = new FormData();
      formData.append('profile_picture', file);

      const response = await fetch(API_ENDPOINTS.profile, {
        method: 'PATCH',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        setUser(data);
        setPhotoPreview(null);
        alert('Photo de profil mise à jour avec succès !');
      } else {
        alert('Erreur lors de la mise à jour de la photo');
        setPhotoPreview(null);
      }
    } catch (error) {
      console.error(error);
      alert('Impossible de mettre à jour la photo');
      setPhotoPreview(null);
    } finally {
      setUploadingPhoto(false);
    }
  };

  const handleLogout = () => {
    localStorage.clear();
    navigate('/');
  };

  if (loading) {
    return (
      <div className="profil-page">
        <div className="loading-container">
          <div className="spinner"></div>
        </div>
      </div>
    );
  }

  if (!user) return null;

  const isActive = (path: string) => location.pathname === path;

  return (
    <div className="profil-page">
      {/* HEADER NAVIGATION WEB PRO */}
      <header className="web-header">
        <div className="header-container">
          <div className="header-left">
            <Link to="/" className="logo">
              <span className="logo-icon">🔷</span>
              <span className="logo-text">PRESTATION</span>
            </Link>
          </div>

          <nav className="header-nav">
            <Link to="/recherche" className={`nav-link ${isActive('/recherche') ? 'active' : ''}`}>
              <Search size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
              Recherche
            </Link>
            <Link to="/boutique" className={`nav-link ${isActive('/boutique') ? 'active' : ''}`}>
              <Store size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
              Boutique
            </Link>
            <Link to="/messages" className={`nav-link ${isActive('/messages') ? 'active' : ''}`}>
              <MessageCircle size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
              Messages
            </Link>
            {user.user_type === 'provider' && (
              <Link to="/ma-boutique" className={`nav-link ${isActive('/ma-boutique') ? 'active' : ''}`}>
                <Store size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                Ma Boutique
              </Link>
            )}
            {user.is_staff && (
              <Link to="/admin/utilisateurs" className={`nav-link admin-link ${isActive('/admin/utilisateurs') ? 'active' : ''}`}>
                <Users size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                Admin
              </Link>
            )}
          </nav>

          <div className="header-right">
            <Link to="/profil" className={`profile-link ${isActive('/profil') ? 'active' : ''}`}>
              {user.profile_picture ? (
                <img src={user.profile_picture} alt="Profil" className="header-avatar" />
              ) : (
                <div className="header-avatar default">
                  {user.first_name[0]}{user.last_name[0]}
                </div>
              )}
              <span className="profile-name-header">{user.first_name}</span>
            </Link>
            <button className="btn-logout-header" onClick={handleLogout}>
              Déconnexion
            </button>
          </div>
        </div>
      </header>

      {/* MAIN CONTENT FULLSCREEN */}
      <main className="profil-main-content">
        <div className="profile-hero">
          <div className="profile-photo-large-container">
            <div className="profile-photo-large">
              {photoPreview ? (
                <img src={photoPreview} alt="Aperçu" className="profile-photo" />
              ) : user.profile_picture ? (
                <img src={user.profile_picture} alt="Profile" className="profile-photo" />
              ) : (
                <div className="default-avatar-large">{user.first_name[0]}{user.last_name[0]}</div>
              )}
            </div>
            <label className="change-photo-btn" htmlFor="photo-input">
              {uploadingPhoto ? '⏳ Envoi...' : '📷 Changer la photo'}
            </label>
            <input 
              type="file" 
              id="photo-input" 
              accept="image/*" 
              onChange={handlePhotoChange}
              style={{ display: 'none' }}
            />
          </div>
          <div className="profile-info-hero">
            <h1 className="profile-name-large">{user.first_name} {user.last_name}</h1>
            <p className="profile-email-large">{user.email}</p>
            <div className="badge-container">
              <div className="badge">
                <span className="badge-text">
                  {user.user_type === 'provider' ? 'Prestataire' : user.user_type === 'admin' ? 'Administrateur' : 'Client'}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Catégories de services - Pour les prestataires */}
        {user.user_type === 'provider' && user.categories && user.categories.length > 0 && (
          <div className="categories-section">
            <h2>Mes services</h2>
            <div className="categories-grid">
              {user.categories.map((category) => (
                <div key={category.id} className="category-card">
                  <span className="category-name">{category.nom}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* GRID CARDS FULLSCREEN */}
        <div className="cards-grid">
          <div className="info-card-full">
            <h2>📋 Informations personnelles</h2>
            <div className="info-grid">
              <div className="info-item-full">
                <span className="info-label">Nom complet</span>
                <span className="info-value">{user.first_name} {user.last_name}</span>
              </div>
              <div className="info-item-full">
                <span className="info-label">Email</span>
                <span className="info-value">{user.email}</span>
              </div>
              <div className="info-item-full">
                <span className="info-label">Téléphone</span>
                <span className="info-value">{user.phone_number || 'Non renseigné'}</span>
              </div>
              <div className="info-item-full">
                <span className="info-label">Type de compte</span>
                <span className="info-value">
                  {user.user_type === 'provider' ? 'Prestataire' : user.user_type === 'admin' ? 'Administrateur' : 'Client'}
                </span>
              </div>
            </div>
          </div>

          <div className="info-card-full">
            <h2>🔗 Liens rapides</h2>
            <div className="quick-links-grid">
              <Link to="/recherche" className="quick-link-card">
                <span className="quick-link-icon">🔍</span>
                <span className="quick-link-text">Rechercher</span>
              </Link>
              <Link to="/messages" className="quick-link-card">
                <span className="quick-link-icon">💬</span>
                <span className="quick-link-text">Messages</span>
              </Link>
              <Link to="/favoris" className="quick-link-card">
                <span className="quick-link-icon">❤️</span>
                <span className="quick-link-text">Favoris</span>
              </Link>
            </div>
          </div>

          {user.user_type === 'provider' && (
            <div className="info-card-full">
              <h2>🏪 Espace Prestataire</h2>
              <div className="quick-links-grid">
                <Link to="/ma-boutique" className="quick-link-card">
                  <span className="quick-link-icon">🏪</span>
                  <span className="quick-link-text">Ma boutique</span>
                </Link>
                <button 
                  onClick={() => setShowPortefeuilleModal(true)}
                  className="quick-link-card"
                  style={{ border: 'none', background: 'none', cursor: 'pointer', width: '100%', textAlign: 'center' }}
                >
                  <span className="quick-link-icon">💰</span>
                  <span className="quick-link-text">Portefeuille</span>
                </button>
                <button 
                  onClick={() => setShowGalleryModal(true)}
                  className="quick-link-card"
                  style={{ border: 'none', background: 'none', cursor: 'pointer', width: '100%', textAlign: 'center' }}
                >
                  <span className="quick-link-icon">🖼️</span>
                  <span className="quick-link-text">Galerie</span>
                </button>
                <Link to="/mes-adresses" className="quick-link-card">
                  <span className="quick-link-icon">📍</span>
                  <span className="quick-link-text">Adresses</span>
                </Link>
              </div>
            </div>
          )}

          {user.is_staff && (
            <div className="info-card-full admin-card">
              <h2>👑 Administration</h2>
              <div className="quick-links-grid">
                <Link to="/admin/utilisateurs" className="quick-link-card">
                  <span className="quick-link-icon">👥</span>
                  <span className="quick-link-text">Utilisateurs</span>
                </Link>
                <Link to="/admin/conversations" className="quick-link-card">
                  <span className="quick-link-icon">💬</span>
                  <span className="quick-link-text">Conversations</span>
                </Link>
                <Link to="/admin/retraits" className="quick-link-card">
                  <span className="quick-link-icon">💰</span>
                  <span className="quick-link-text">Retraits</span>
                </Link>
                <Link to="/validation-photos" className="quick-link-card">
                  <span className="quick-link-icon">🖼️</span>
                  <span className="quick-link-text">Validation</span>
                </Link>
              </div>
            </div>
          )}

          <div className="info-card-full">
            <h2>⚙️ Paramètres</h2>
            <div className="quick-links-grid">
              <Link to="/securite" className="quick-link-card">
                <span className="quick-link-icon">🔒</span>
                <span className="quick-link-text">Sécurité</span>
              </Link>
              <Link to="/aide" className="quick-link-card">
                <span className="quick-link-icon">❓</span>
                <span className="quick-link-text">Aide</span>
              </Link>
              <Link to="/a-propos" className="quick-link-card">
                <span className="quick-link-icon">ℹ️</span>
                <span className="quick-link-text">À propos</span>
              </Link>
              <Link to="/don" className="quick-link-card donation">
                <span className="quick-link-icon">❤️</span>
                <span className="quick-link-text">Faire un don</span>
              </Link>
            </div>
          </div>
        </div>
      </main>

      {/* Modal de galerie photos */}
      {user && showGalleryModal && (
        <GalleryModal
          visible={showGalleryModal}
          onClose={() => setShowGalleryModal(false)}
          userId={user.id}
          readOnly={false}
        />
      )}

      {/* Modal Portefeuille */}
      {user && showPortefeuilleModal && (
        <ModalPortefeuille
          visible={showPortefeuilleModal}
          onClose={() => setShowPortefeuilleModal(false)}
          userId={user.id}
          userName={`${user.first_name} ${user.last_name}`}
          onNavigateToHistory={() => {
            setShowPortefeuilleModal(false);
            navigate('/historique-paiements');
          }}
        />
      )}
    </div>
  );
};

export default Profil;
