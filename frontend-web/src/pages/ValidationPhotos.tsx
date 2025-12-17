import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import galleryService, { type PhotoGallery } from '../services/galleryService';
import './ValidationPhotos.css';

const ValidationPhotos: React.FC = () => {
  const navigate = useNavigate();
  const [photos, setPhotos] = useState<PhotoGallery[]>([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedPhoto, setSelectedPhoto] = useState<PhotoGallery | null>(null);
  const [showRefuseModal, setShowRefuseModal] = useState(false);
  const [refuseReason, setRefuseReason] = useState('');

  useEffect(() => {
    chargerPhotosEnAttente();
  }, []);

  const chargerPhotosEnAttente = async () => {
    try {
      setLoading(true);
      const response = await galleryService.getPhotosEnAttente();
      
      if (response.success && response.photos) {
        setPhotos(response.photos);
        console.log(`📸 ${response.photos.length} photos en attente chargées`);
      } else {
        setPhotos([]);
      }
    } catch (error) {
      console.error('❌ Erreur chargement photos:', error);
      alert('Impossible de charger les photos en attente');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = useCallback(async () => {
    setRefreshing(true);
    await chargerPhotosEnAttente();
    setRefreshing(false);
  }, []);

  const validerPhoto = async (photoId: number) => {
    if (!window.confirm('✅ Cette photo sera visible publiquement. Confirmez-vous la validation ?')) {
      return;
    }

    try {
      setLoading(true);
      const response = await galleryService.validerPhoto(photoId);
      
      if (response.success) {
        alert('✅ Photo validée avec succès');
        await chargerPhotosEnAttente();
        setSelectedPhoto(null);
      } else {
        alert(`❌ Erreur: ${response.message || 'Impossible de valider la photo'}`);
      }
    } catch (error) {
      console.error('❌ Erreur validation:', error);
      alert('❌ Une erreur est survenue');
    } finally {
      setLoading(false);
    }
  };

  const ouvrirModalRefus = (photo: PhotoGallery) => {
    setSelectedPhoto(photo);
    setShowRefuseModal(true);
    setRefuseReason('');
  };

  const refuserPhoto = async () => {
    if (!selectedPhoto) return;

    const motif = refuseReason.trim() || 'Photo refusée par l\'administrateur';

    try {
      setLoading(true);
      const response = await galleryService.refuserPhoto(selectedPhoto.id, motif);
      
      if (response.success) {
        alert('✅ Photo refusée');
        await chargerPhotosEnAttente();
        setSelectedPhoto(null);
        setShowRefuseModal(false);
        setRefuseReason('');
      } else {
        alert(`❌ Erreur: ${response.message || 'Impossible de refuser la photo'}`);
      }
    } catch (error) {
      console.error('❌ Erreur refus:', error);
      alert('❌ Une erreur est survenue');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const renderEmpty = () => (
    <div className="validation-empty-container">
      <div className="validation-empty-icon">✅</div>
      <h3 className="validation-empty-title">Aucune photo en attente</h3>
      <p className="validation-empty-text">
        Toutes les photos ont été validées ou refusées
      </p>
    </div>
  );

  return (
    <div className="validation-page">
      {/* Header */}
      <div className="validation-header">
        <div className="validation-header-content">
          <button onClick={() => navigate(-1)} className="validation-back-button">
            ← Retour
          </button>
          <h1 className="validation-header-title">Validation des photos</h1>
          <button 
            onClick={onRefresh} 
            className="validation-refresh-button"
            disabled={refreshing}
          >
            {refreshing ? '⏳' : '🔄'} Actualiser
          </button>
        </div>
      </div>

      {/* Badge compteur */}
      <div className="validation-counter-badge">
        <span className="validation-counter-icon">🖼️</span>
        <span className="validation-counter-text">
          {photos.length} photo{photos.length > 1 ? 's' : ''} en attente
        </span>
      </div>

      {/* Contenu */}
      <div className="validation-content">
        {loading && !refreshing ? (
          <div className="validation-loading-container">
            <div className="validation-spinner"></div>
            <p className="validation-loading-text">Chargement...</p>
          </div>
        ) : photos.length === 0 ? (
          renderEmpty()
        ) : (
          <div className="validation-photos-grid">
            {photos.map((photo) => (
              <div key={photo.id} className="validation-photo-card">
                <div 
                  className="validation-photo-image-container"
                  onClick={() => setSelectedPhoto(photo)}
                >
                  <img 
                    src={photo.image_url} 
                    alt={`Photo de ${photo.provider_name}`}
                    className="validation-photo-image"
                  />
                  <div className="validation-photo-overlay">
                    <span className="validation-photo-zoom-icon">🔍</span>
                  </div>
                </div>

                <div className="validation-photo-info">
                  <div className="validation-provider-info">
                    <div className="validation-provider-icon">👤</div>
                    <div className="validation-provider-text">
                      <div className="validation-provider-name">{photo.provider_name}</div>
                      <div className="validation-provider-id">ID: {photo.provider_id}</div>
                    </div>
                  </div>

                  <div className="validation-photo-meta">
                    <span className="validation-photo-date">
                      🕒 {formatDate(photo.uploaded_at)}
                    </span>
                  </div>

                  <div className="validation-action-buttons">
                    <button
                      className="validation-action-button validation-validate-button"
                      onClick={() => validerPhoto(photo.id)}
                      disabled={loading}
                    >
                      <span className="validation-button-icon">✅</span>
                      <span className="validation-button-text">Valider</span>
                    </button>

                    <button
                      className="validation-action-button validation-refuse-button"
                      onClick={() => ouvrirModalRefus(photo)}
                      disabled={loading}
                    >
                      <span className="validation-button-icon">❌</span>
                      <span className="validation-button-text">Refuser</span>
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Modal de visualisation détaillée */}
      {selectedPhoto && !showRefuseModal && (
        <div className="validation-modal-overlay" onClick={() => setSelectedPhoto(null)}>
          <div className="validation-modal-content" onClick={(e) => e.stopPropagation()}>
            <button
              className="validation-modal-close"
              onClick={() => setSelectedPhoto(null)}
            >
              ✕
            </button>

            <div className="validation-modal-image-container">
              <img
                src={selectedPhoto.image_url}
                alt={`Photo de ${selectedPhoto.provider_name}`}
                className="validation-modal-image"
              />
            </div>

            <div className="validation-modal-info">
              <h3 className="validation-modal-provider-name">{selectedPhoto.provider_name}</h3>
              <p className="validation-modal-provider-id">ID Prestataire: {selectedPhoto.provider_id}</p>
              <p className="validation-modal-date">
                Uploadée le {new Date(selectedPhoto.uploaded_at).toLocaleString('fr-FR')}
              </p>
            </div>

            <div className="validation-modal-actions">
              <button
                className="validation-modal-button validation-modal-validate-button"
                onClick={() => validerPhoto(selectedPhoto.id)}
                disabled={loading}
              >
                <span className="validation-modal-button-icon">✅</span>
                <span className="validation-modal-button-text">Valider cette photo</span>
              </button>

              <button
                className="validation-modal-button validation-modal-refuse-button"
                onClick={() => {
                  setShowRefuseModal(true);
                }}
                disabled={loading}
              >
                <span className="validation-modal-button-icon">❌</span>
                <span className="validation-modal-button-text">Refuser cette photo</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal de refus avec motif */}
      {showRefuseModal && selectedPhoto && (
        <div className="validation-modal-overlay" onClick={() => setShowRefuseModal(false)}>
          <div className="validation-refuse-modal-content" onClick={(e) => e.stopPropagation()}>
            <button
              className="validation-modal-close"
              onClick={() => {
                setShowRefuseModal(false);
                setRefuseReason('');
              }}
            >
              ✕
            </button>

            <h3 className="validation-refuse-modal-title">❌ Refuser cette photo</h3>
            <p className="validation-refuse-modal-text">
              Indiquez la raison du refus (optionnel) :
            </p>

            <textarea
              className="validation-refuse-textarea"
              placeholder="Ex: Photo inappropriée, contient des informations de contact, qualité insuffisante..."
              value={refuseReason}
              onChange={(e) => setRefuseReason(e.target.value)}
              rows={4}
            />

            <div className="validation-refuse-modal-actions">
              <button
                className="validation-refuse-modal-button validation-refuse-cancel-button"
                onClick={() => {
                  setShowRefuseModal(false);
                  setRefuseReason('');
                }}
              >
                Annuler
              </button>
              <button
                className="validation-refuse-modal-button validation-refuse-confirm-button"
                onClick={refuserPhoto}
                disabled={loading}
              >
                {loading ? 'Refus en cours...' : 'Confirmer le refus'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ValidationPhotos;
