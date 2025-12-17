import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { MapContainer, TileLayer, Marker, useMapEvents, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { API_BASE_URL } from '../config/api';
import WebHeader from '../components/WebHeader';
import './MesAdresses.css';

// Fix pour les icônes Leaflet
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

// Icône personnalisée pour le marqueur
const customIcon = new L.Icon({
  iconUrl: 'data:image/svg+xml;base64,' + btoa(`
    <svg xmlns="http://www.w3.org/2000/svg" width="32" height="42" viewBox="0 0 32 42">
      <path fill="#00BFFF" stroke="#FFFFFF" stroke-width="2" d="M16 0C9.373 0 4 5.373 4 12c0 9 12 24 12 24s12-15 12-24c0-6.627-5.373-12-12-12zm0 16c-2.209 0-4-1.791-4-4s1.791-4 4-4 4 1.791 4 4-1.791 4-4 4z"/>
    </svg>
  `),
  iconSize: [32, 42],
  iconAnchor: [16, 42],
  popupAnchor: [0, -42],
});

// Composant pour gérer les événements de la carte
function MapEvents({ onMapClick }: { onMapClick: (latlng: L.LatLng) => void }) {
  useMapEvents({
    click(e) {
      onMapClick(e.latlng);
    },
  });
  return null;
}

// Composant pour centrer la carte
function MapController({ center, zoom }: { center: [number, number]; zoom: number }) {
  const map = useMap();
  
  useEffect(() => {
    map.setView(center, zoom);
  }, [center, zoom, map]);
  
  return null;
}

interface LocationData {
  latitude: number;
  longitude: number;
  address: string;
}

const MesAdresses: React.FC = () => {
  const navigate = useNavigate();

  const [markerPosition, setMarkerPosition] = useState<[number, number]>([48.8566, 2.3522]); // Paris par défaut
  const [mapCenter, setMapCenter] = useState<[number, number]>([48.8566, 2.3522]);
  const [mapZoom, setMapZoom] = useState(13);
  const [adresse, setAdresse] = useState('');
  const [chargement, setChargement] = useState(true);
  const [sauvegarde, setSauvegarde] = useState(false);

  useEffect(() => {
    chargerLocalisationActuelle();
  }, []);

  const chargerLocalisationActuelle = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        async (position) => {
          const newLocation: [number, number] = [
            position.coords.latitude,
            position.coords.longitude,
          ];
          setMarkerPosition(newLocation);
          setMapCenter(newLocation);
          setMapZoom(15);
          await obtenirAdresse(newLocation[0], newLocation[1]);
          setChargement(false);
        },
        (error) => {
          console.error('❌ Erreur géolocalisation:', error);
          alert('Impossible d\'obtenir votre position. Vous pouvez cliquer sur la carte pour sélectionner votre localisation.');
          setChargement(false);
        }
      );
    } else {
      alert('Votre navigateur ne supporte pas la géolocalisation.');
      setChargement(false);
    }
  };

  const obtenirAdresse = async (latitude: number, longitude: number) => {
    try {
      // Utiliser l'API Nominatim d'OpenStreetMap pour le géocodage inverse
      const response = await fetch(
        `https://nominatim.openstreetmap.org/reverse?format=json&lat=${latitude}&lon=${longitude}&zoom=18&addressdetails=1`,
        {
          headers: {
            'Accept-Language': 'fr',
          },
        }
      );

      if (response.ok) {
        const data = await response.json();
        const adresseFormatee = data.display_name || `${latitude.toFixed(6)}, ${longitude.toFixed(6)}`;
        setAdresse(adresseFormatee);
      } else {
        setAdresse(`${latitude.toFixed(6)}, ${longitude.toFixed(6)}`);
      }
    } catch (error) {
      console.error('❌ Erreur lors de la récupération de l\'adresse:', error);
      setAdresse(`${latitude.toFixed(6)}, ${longitude.toFixed(6)}`);
    }
  };

  const handleMapClick = async (latlng: L.LatLng) => {
    const newPosition: [number, number] = [latlng.lat, latlng.lng];
    setMarkerPosition(newPosition);
    await obtenirAdresse(latlng.lat, latlng.lng);
  };

  const sauvegarderLocalisation = async () => {
    try {
      setSauvegarde(true);

      const token = localStorage.getItem('token');

      if (!token) {
        alert('Session expirée. Veuillez vous reconnecter.');
        navigate('/connexion');
        return;
      }

      const locationData: LocationData = {
        latitude: markerPosition[0],
        longitude: markerPosition[1],
        address: adresse,
      };

      // Sauvegarder localement
      localStorage.setItem('userLocation', JSON.stringify(locationData));

      // Envoyer au backend
      const response = await fetch(`${API_BASE_URL}/api/v1/auth/profile/location/`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          latitude: markerPosition[0],
          longitude: markerPosition[1],
          address: adresse,
        }),
      });

      if (response.ok) {
        alert('✅ Votre localisation a été enregistrée avec succès !');
        navigate('/profil');
      } else {
        const errorData = await response.json();
        console.error('Erreur serveur:', errorData);
        alert('⚠️ Localisation sauvegardée localement, mais la synchronisation serveur a échoué.');
      }
    } catch (error) {
      console.error('❌ Erreur lors de la sauvegarde:', error);
      alert('Erreur lors de la sauvegarde de la localisation.');
    } finally {
      setSauvegarde(false);
    }
  };

  return (
    <div className="page-with-header">
      <WebHeader />

      <main className="mes-adresses-container">
        {/* En-tête */}
        <div className="adresses-header">
          <button className="back-button" onClick={() => navigate(-1)}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/>
            </svg>
          </button>
          <h1>Sélectionner ma localisation</h1>
          <button className="relocate-button" onClick={chargerLocalisationActuelle}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 8c-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4-1.79-4-4-4zm8.94 3c-.46-4.17-3.77-7.48-7.94-7.94V1h-2v2.06C6.83 3.52 3.52 6.83 3.06 11H1v2h2.06c.46 4.17 3.77 7.48 7.94 7.94V23h2v-2.06c4.17-.46 7.48-3.77 7.94-7.94H23v-2h-2.06zM12 19c-3.87 0-7-3.13-7-7s3.13-7 7-7 7 3.13 7 7-3.13 7-7 7z"/>
            </svg>
          </button>
        </div>

        {chargement ? (
          <div className="loading-state">
            <div className="loader"></div>
            <p>Chargement de la carte...</p>
          </div>
        ) : (
          <>
            {/* Carte Leaflet */}
            <div className="map-container">
              <MapContainer
                center={mapCenter}
                zoom={mapZoom}
                scrollWheelZoom={true}
                className="leaflet-map"
              >
                <MapController center={mapCenter} zoom={mapZoom} />
                <MapEvents onMapClick={handleMapClick} />
                
                <TileLayer
                  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />

                <Marker
                  position={markerPosition}
                  icon={customIcon}
                  draggable={true}
                  eventHandlers={{
                    dragend: async (e) => {
                      const marker = e.target;
                      const position = marker.getLatLng();
                      const newPos: [number, number] = [position.lat, position.lng];
                      setMarkerPosition(newPos);
                      await obtenirAdresse(position.lat, position.lng);
                    },
                  }}
                />
              </MapContainer>

              {/* Instructions */}
              <div className="map-instructions">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/>
                </svg>
                <span>Cliquez sur la carte ou déplacez le marqueur pour sélectionner votre localisation</span>
              </div>
            </div>

            {/* Carte d'information */}
            <div className="address-card">
              <div className="address-header">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
                </svg>
                <h3>Adresse sélectionnée</h3>
              </div>
              <p className="address-text">
                {adresse || 'Cliquez sur la carte pour sélectionner une adresse'}
              </p>
              <div className="coords-container">
                <span className="coords-text">
                  📍 Lat: {markerPosition[0].toFixed(6)}, Long: {markerPosition[1].toFixed(6)}
                </span>
              </div>
            </div>

            {/* Bouton de sauvegarde */}
            <div className="button-container">
              <button
                className="save-button"
                onClick={sauvegarderLocalisation}
                disabled={sauvegarde}
              >
                {sauvegarde ? (
                  <>
                    <div className="small-loader"></div>
                    <span>Enregistrement...</span>
                  </>
                ) : (
                  <>
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/>
                    </svg>
                    <span>Enregistrer cette localisation</span>
                  </>
                )}
              </button>
            </div>
          </>
        )}
      </main>
    </div>
  );
};

export default MesAdresses;
