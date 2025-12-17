import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { API_ENDPOINTS, API_BASE_URL } from '../config/api';
import WebHeader from '../components/WebHeader';
import GalleryModal from '../components/GalleryModal';
import './Recherche.css';

// Fix pour les icônes Leaflet
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

// Fonction pour créer une icône avec photo de profil
const createProfileIcon = (photoUrl: string | null, firstName: string) => {
  const size = 56;
  const borderWidth = 3;
  
  // Si pas de photo, utiliser un avatar par défaut avec initiale
  const initial = firstName.charAt(0).toUpperCase();
  
  const iconHtml = photoUrl
    ? `<div style="
        width: ${size}px;
        height: ${size}px;
        border-radius: 50%;
        border: ${borderWidth}px solid #00BFFF;
        overflow: hidden;
        background: white;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        cursor: pointer;
        transition: transform 0.2s;
      ">
        <img 
          src="${photoUrl}" 
          style="width: 100%; height: 100%; object-fit: cover;"
          onerror="this.style.display='none'; this.parentElement.innerHTML='<div style=\\'width:100%;height:100%;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#00BFFF,#0099CC);color:white;font-size:24px;font-weight:bold;\\'>${initial}</div>';"
        />
      </div>`
    : `<div style="
        width: ${size}px;
        height: ${size}px;
        border-radius: 50%;
        border: ${borderWidth}px solid #00BFFF;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, #00BFFF 0%, #0099CC 100%);
        color: white;
        font-size: 24px;
        font-weight: bold;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        cursor: pointer;
      ">${initial}</div>`;

  return L.divIcon({
    html: iconHtml,
    className: 'custom-profile-marker',
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
    popupAnchor: [0, -(size / 2) - 10],
  });
};

// Icône pour la position de l'utilisateur
const userIcon = new L.Icon({
  iconUrl: 'data:image/svg+xml;base64,' + btoa(`
    <svg xmlns="http://www.w3.org/2000/svg" width="32" height="42" viewBox="0 0 32 42">
      <path fill="#4285F4" stroke="#FFFFFF" stroke-width="2" d="M16 0C9.373 0 4 5.373 4 12c0 9 12 24 12 24s12-15 12-24c0-6.627-5.373-12-12-12zm0 16c-2.209 0-4-1.791-4-4s1.791-4 4-4 4 1.791 4 4-1.791 4-4 4z"/>
    </svg>
  `),
  iconSize: [32, 42],
  iconAnchor: [16, 42],
  popupAnchor: [0, -42],
});

// Composant pour centrer la carte
function MapController({ center, zoom }: { center: [number, number]; zoom: number }) {
  const map = useMap();
  
  useEffect(() => {
    map.setView(center, zoom);
  }, [center, zoom, map]);
  
  return null;
}

// Helper pour construire l'URL complète de l'image
const getFullImageUrl = (imageUrl: string | null): string | null => {
  if (!imageUrl) {
    console.log('🔴 getFullImageUrl: imageUrl est null ou vide');
    return null;
  }
  
  console.log('🔵 getFullImageUrl: imageUrl reçue =', imageUrl);
  
  // Le backend retourne maintenant des URLs complètes avec build_absolute_uri()
  // Si l'URL est déjà complète (commence par http:// ou https://), la retourner telle quelle
  if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
    console.log('✅ getFullImageUrl: URL complète depuis le backend =', imageUrl);
    return imageUrl;
  }
  
  // Fallback : Si c'est un chemin relatif (ancien comportement), ajouter l'API_BASE_URL
  const fullUrl = `${API_BASE_URL}${imageUrl.startsWith('/') ? '' : '/'}${imageUrl}`;
  console.log('🟢 getFullImageUrl: URL construite (fallback) =', fullUrl);
  return fullUrl;
};

interface Categorie {
  id: number;
  nom: string;
  description?: string;
  icone?: string;
  pole?: string;
}

interface Prestataire {
  id: number;
  prestataire_profile_id: number;
  first_name: string;
  last_name: string;
  profile_picture: string | null;
  latitude: number;
  longitude: number;
  rating: number;
  total_reviews: number;
  is_available: boolean;
}

const Recherche: React.FC = () => {
  const navigate = useNavigate();

  const [prestataires, setPrestataires] = useState<Prestataire[]>([]);
  const [chargement, setChargement] = useState(false);

  const [categories, setCategories] = useState<Categorie[]>([]);
  const [categorieSelectionnee, setCategorieSelectionnee] = useState<number | null>(null);
  const [afficherModalCategories, setAfficherModalCategories] = useState(false);
  const [mapCenter, setMapCenter] = useState<[number, number]>([48.8566, 2.3522]); // Paris par défaut
  const [userLocation, setUserLocation] = useState<[number, number] | null>(null);
  const [mapZoom, setMapZoom] = useState(12);
  
  // État pour la galerie de photos
  const [showGalleryModal, setShowGalleryModal] = useState(false);
  const [selectedProviderId, setSelectedProviderId] = useState<number | null>(null);

  useEffect(() => {
    chargerCategories();
    obtenirPositionUtilisateur();
  }, []);

  useEffect(() => {
    if (categorieSelectionnee) {
      chargerPrestataires(categorieSelectionnee);
    }
  }, [categorieSelectionnee]);

  const obtenirPositionUtilisateur = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const newLocation: [number, number] = [
            position.coords.latitude,
            position.coords.longitude,
          ];
          setUserLocation(newLocation);
          setMapCenter(newLocation);
          setMapZoom(14);
          console.log('✅ Position obtenue:', newLocation);
        },
        (error) => {
          console.error('❌ Erreur géolocalisation:', error);
          alert('Impossible d\'obtenir votre position. Veuillez activer la géolocalisation.');
        }
      );
    } else {
      console.warn('⚠️ Géolocalisation non supportée');
      alert('Votre navigateur ne supporte pas la géolocalisation.');
    }
  };

  const chargerCategories = () => {
    const categoriesMock: Categorie[] = [
      { id: 101, nom: 'Ménage et Nettoyage', description: 'Entretien régulier, grand ménage', pole: 'Entretien & Gestion' },
      { id: 102, nom: 'Repassage et Linge', description: 'Repassage à domicile, lessive', pole: 'Entretien & Gestion' },
      { id: 103, nom: 'Jardinage & Extérieurs', description: 'Tonte, taille de haies', pole: 'Entretien & Gestion' },
      { id: 104, nom: 'Conciergerie & Gardiennage', description: 'Surveillance, relevé courrier', pole: 'Entretien & Gestion' },
      { id: 105, nom: 'Organisation & Rangement', description: 'Home Organising, tri documents', pole: 'Entretien & Gestion' },
      { id: 201, nom: 'Petits Travaux', description: 'Montage meubles, fixation', pole: 'Bricolage & Dépannage' },
      { id: 202, nom: 'Plomberie', description: 'Petites fuites, débouchage', pole: 'Bricolage & Dépannage' },
      { id: 203, nom: 'Électricité', description: 'Installation luminaires', pole: 'Bricolage & Dépannage' },
      { id: 204, nom: 'Peinture & Rénovation', description: 'Peinture intérieure', pole: 'Bricolage & Dépannage' },
      { id: 205, nom: 'Déménagement & Manutention', description: 'Aide port charges', pole: 'Bricolage & Dépannage' },
      { id: 301, nom: 'Garde d\'Enfants', description: 'Babysitting occasionnel', pole: 'Famille & Éducation' },
      { id: 302, nom: 'Soutien Scolaire', description: 'Cours particuliers', pole: 'Famille & Éducation' },
      { id: 303, nom: 'Cours à Domicile', description: 'Langues, musique, coaching', pole: 'Famille & Éducation' },
      { id: 304, nom: 'Aide aux Devoirs', description: 'Supervision devoirs', pole: 'Famille & Éducation' },
      { id: 401, nom: 'Beauté & Coiffure', description: 'Coiffure, esthétique', pole: 'Services Personnels' },
      { id: 402, nom: 'Sport & Relaxation', description: 'Coaching, yoga, massages', pole: 'Services Personnels' },
      { id: 403, nom: 'Livraison de Proximité', description: 'Livraison courses, repas', pole: 'Services Personnels' },
      { id: 404, nom: 'Couture & Retouches', description: 'Ourlets, réparation', pole: 'Services Personnels' },
      { id: 501, nom: 'Assistance Informatique', description: 'Installation, dépannage', pole: 'Assistance Numérique' },
      { id: 502, nom: 'Assistance Administrative', description: 'Aide déclarations', pole: 'Assistance Numérique' },
      { id: 503, nom: 'Sécurité & Domotique', description: 'Systèmes sécurité', pole: 'Assistance Numérique' },
      { id: 601, nom: 'Soins Animaux', description: 'Promenade, Pet-sitting', pole: 'Services Spécialisés' },
      { id: 602, nom: 'Chef à Domicile', description: 'Préparation repas', pole: 'Services Spécialisés' },
      { id: 603, nom: 'Aide à la Personne', description: 'Assistance seniors', pole: 'Services Spécialisés' },
      { id: 604, nom: 'Entretien de Véhicules', description: 'Lavage voiture', pole: 'Services Spécialisés' },
    ];
    setCategories(categoriesMock);
  };

  const chargerPrestataires = async (categoryId: number) => {
    try {
      setChargement(true);
      console.log('🔍 Chargement des prestataires pour catégorie:', categoryId);

      const url = `${API_ENDPOINTS.providersByCategory}?category_id=${categoryId}`;
      console.log('🌐 URL de la requête:', url);
      
      const response = await fetch(url);

      if (!response.ok) {
        throw new Error('Erreur lors du chargement des prestataires');
      }

      const data = await response.json();
      console.log('📊 Prestataires chargés:', data.count);
      console.log('📋 Données brutes complètes:', JSON.stringify(data, null, 2));

      const prestatairesAvecPhotos = await Promise.all(
        data.prestataires.map(async (p: Prestataire) => {
          console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
          console.log(`👤 Prestataire ${p.first_name} ${p.last_name}:`, {
            id: p.id,
            profile_picture_raw: p.profile_picture,
            latitude: p.latitude,
            longitude: p.longitude,
          });

          // Construire l'URL complète de la photo si elle existe
          const photoUrl = p.profile_picture ? getFullImageUrl(p.profile_picture) : null;
          
          console.log(`🖼️ Photo URL FINALE pour ${p.first_name}:`, photoUrl);

          // Ne pas utiliser le cache localStorage car il peut contenir des URLs invalides
          // On utilise toujours l'URL fraîche du backend
          if (photoUrl) {
            // Sauvegarder l'URL complète dans le cache (pas le chemin relatif)
            localStorage.setItem(`profilePhoto_${p.id}`, photoUrl);
            console.log(`✅ Photo URL complète sauvegardée en cache pour ${p.first_name}`);
          }

          const finalPrestataire = {
            ...p,
            profile_picture: photoUrl, // Toujours utiliser l'URL complète depuis le backend
          };
          
          console.log(`📦 Prestataire final pour ${p.first_name}:`, finalPrestataire);
          console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');

          return finalPrestataire;
        })
      );

      console.log('✨ LISTE FINALE DES PRESTATAIRES:', prestatairesAvecPhotos);
      setPrestataires(prestatairesAvecPhotos);
    } catch (error) {
      console.error('❌ Erreur chargement prestataires:', error);
      alert('Impossible de charger les prestataires.');
    } finally {
      setChargement(false);
    }
  };

  const ecrireMessage = (prestataire: Prestataire) => {
    // Naviguer vers la conversation avec l'ID du prestataire
    navigate(`/conversation/${prestataire.id}`, {
      state: {
        otherUserName: `${prestataire.first_name} ${prestataire.last_name}`,
        otherUserPhoto: prestataire.profile_picture,
      },
    });
  };

  return (
    <div className="page-with-header">
      <WebHeader />
      
      <main className="main-content-recherche">
        {/* Barre de recherche */}
        <div className="search-header-web">
          <button className="category-button-web" onClick={() => setAfficherModalCategories(true)}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M4 8h4V4H4v4zm6 12h4v-4h-4v4zm-6 0h4v-4H4v4zm0-6h4v-4H4v4zm6 0h4v-4h-4v4zm6-10v4h4V4h-4zm-6 4h4V4h-4v4zm6 6h4v-4h-4v4zm0 6h4v-4h-4v4z"/>
            </svg>
            <span>Catégories</span>
          </button>

          <div className="search-input-container-web">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
              <path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/>
            </svg>
            <input
              type="text"
              className="search-input-web"
              value={categorieSelectionnee ? categories.find(c => c.id === categorieSelectionnee)?.nom || '' : ''}
              placeholder="Sélectionner une catégorie..."
              readOnly
              onClick={() => setAfficherModalCategories(true)}
            />
          </div>

          <button className="location-button-web" onClick={obtenirPositionUtilisateur}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 8c-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4-1.79-4-4-4zm8.94 3c-.46-4.17-3.77-7.48-7.94-7.94V1h-2v2.06C6.83 3.52 3.52 6.83 3.06 11H1v2h2.06c.46 4.17 3.77 7.48 7.94 7.94V23h2v-2.06c4.17-.46 7.48-3.77 7.94-7.94H23v-2h-2.06zM12 19c-3.87 0-7-3.13-7-7s3.13-7 7-7 7 3.13 7 7-3.13 7-7 7z"/>
            </svg>
            <span>Ma position</span>
          </button>
        </div>

        {/* Badge nombre de prestataires */}
        {prestataires.length > 0 && (
          <div className="count-badge-web">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
              <path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"/>
            </svg>
            <span>{prestataires.length} prestataire{prestataires.length > 1 ? 's' : ''} disponible{prestataires.length > 1 ? 's' : ''}</span>
          </div>
        )}

        {/* CARTE LEAFLET (OpenStreetMap) - GRATUITE, SANS CLÉ API */}
        <div className="map-container-web">
          <MapContainer
            center={mapCenter}
            zoom={mapZoom}
            scrollWheelZoom={true}
            className="leaflet-map-web"
          >
            <MapController center={mapCenter} zoom={mapZoom} />
            
            {/* Tuiles OpenStreetMap */}
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />

            {/* Marqueur position utilisateur */}
            {userLocation && (
              <Marker position={userLocation} icon={userIcon}>
                <Popup>
                  <div className="map-popup-content">
                    <strong>📍 Votre position</strong>
                  </div>
                </Popup>
              </Marker>
            )}

            {/* Marqueurs prestataires */}
            {prestataires.map((prestataire) => (
              <Marker
                key={prestataire.id}
                position={[prestataire.latitude, prestataire.longitude]}
                icon={createProfileIcon(prestataire.profile_picture, prestataire.first_name)}
                eventHandlers={{
                  click: () => {
                    setMapCenter([prestataire.latitude, prestataire.longitude]);
                    setMapZoom(15);
                  },
                }}
              >
                <Popup>
                  <div className="map-popup-content">
                    <div className="map-popup-header">
                      {prestataire.profile_picture ? (
                        <img 
                          src={prestataire.profile_picture} 
                          alt={prestataire.first_name} 
                          className="map-popup-avatar"
                          onError={(e) => {
                            console.error('❌ Erreur chargement image pour', prestataire.first_name, ':', prestataire.profile_picture);
                            // Remplacer par le placeholder
                            const img = e.target as HTMLImageElement;
                            img.style.display = 'none';
                            const parent = img.parentElement;
                            if (parent) {
                              const placeholder = document.createElement('div');
                              placeholder.className = 'map-popup-avatar-placeholder';
                              placeholder.innerHTML = `
                                <svg width="32" height="32" viewBox="0 0 24 24" fill="currentColor">
                                  <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
                                </svg>
                              `;
                              parent.appendChild(placeholder);
                            }
                          }}
                          onLoad={() => {
                            console.log('✅ Image chargée pour', prestataire.first_name, ':', prestataire.profile_picture);
                          }}
                        />
                      ) : (
                        <div className="map-popup-avatar-placeholder">
                          <svg width="32" height="32" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
                          </svg>
                        </div>
                      )}
                      <div>
                        <h3 className="map-popup-name">
                          {prestataire.first_name} {prestataire.last_name}
                        </h3>
                        <div className="map-popup-rating">
                          ⭐ {prestataire.rating.toFixed(1)} • {prestataire.total_reviews} avis
                        </div>
                      </div>
                    </div>
                    <div style={{ display: 'flex', gap: '8px', marginTop: '12px' }}>
                      <button 
                        className="map-popup-button" 
                        onClick={() => ecrireMessage(prestataire)}
                        style={{ flex: 1 }}
                      >
                        💬 Contacter
                      </button>
                      <button 
                        className="map-popup-button" 
                        onClick={() => {
                          setSelectedProviderId(prestataire.id);
                          setShowGalleryModal(true);
                        }}
                        style={{ flex: 1, background: 'linear-gradient(135deg, #10B981 0%, #059669 100%)' }}
                      >
                        🖼️ Galerie
                      </button>
                    </div>
                  </div>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </div>

        {/* Message si aucune catégorie sélectionnée */}
        {!categorieSelectionnee && (
          <div className="empty-state-web">
            <svg width="100" height="100" viewBox="0 0 24 24" fill="currentColor">
              <path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/>
            </svg>
            <h2>Sélectionnez une catégorie</h2>
            <p>Choisissez une catégorie pour voir les prestataires sur la carte</p>
          </div>
        )}

        {/* Message si catégorie sélectionnée mais aucun prestataire */}
        {categorieSelectionnee && prestataires.length === 0 && !chargement && (
          <div className="empty-state-web">
            <svg width="100" height="100" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
            </svg>
            <h2>Aucun prestataire</h2>
            <p>Aucun prestataire disponible dans cette catégorie pour le moment</p>
          </div>
        )}

        {afficherModalCategories && (
          <div className="modal-overlay-web" onClick={() => setAfficherModalCategories(false)}>
            <div className="modal-content-web" onClick={(e) => e.stopPropagation()}>
              <div className="modal-header-web">
                <h2>Choisir une catégorie ({categories.length})</h2>
                <button onClick={() => setAfficherModalCategories(false)}>
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
                  </svg>
                </button>
              </div>
              <div className="categories-list-web">
                {categories.map((categorie) => (
                  <div
                    key={categorie.id}
                    className={`categorie-item-web ${categorieSelectionnee === categorie.id ? 'selected' : ''}`}
                    onClick={() => {
                      setCategorieSelectionnee(categorie.id);
                      setAfficherModalCategories(false);
                    }}
                  >
                    <div>
                      <h3>{categorie.nom}</h3>
                      <p>{categorie.description}</p>
                    </div>
                    {categorieSelectionnee === categorie.id && (
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/>
                      </svg>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Modal Galerie Photos (lecture seule) */}
        {showGalleryModal && selectedProviderId && (
          <GalleryModal
            visible={showGalleryModal}
            onClose={() => {
              setShowGalleryModal(false);
              setSelectedProviderId(null);
            }}
            userId={selectedProviderId}
            readOnly={true}
          />
        )}
      </main>
    </div>
  );
};

export default Recherche;
