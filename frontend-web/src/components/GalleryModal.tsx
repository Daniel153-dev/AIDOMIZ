import React, { useState, useEffect } from 'react';
import galleryService, { type PhotoGallery } from '../services/galleryService';
import './GalleryModal.css';

const MAX_PHOTOS = 9;

interface GalleryModalProps {
  visible: boolean;
  onClose: () => void;
  userId: number;
  readOnly?: boolean;
}

const GalleryModal: React.FC<GalleryModalProps> = ({
  visible,
  onClose,
  userId,
  readOnly = false,
}) => {
  const [photos, setPhotos] = useState<PhotoGallery[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedPhoto, setSelectedPhoto] = useState<PhotoGallery | null>(null);

  useEffect(() => {
    if (visible) {
      chargerPhotos();
    }
  }, [visible, userId]);

  const chargerPhotos = async () => {
    try {
      setLoading(true);
      console.log(`🔍 Chargement photos pour userId: ${userId}, readOnly: ${readOnly}`);
      console.log(`🔐 Mode: ${readOnly ? 'LECTURE SEULE (boutons suppression cachés)' : 'ÉDITION (boutons suppression visibles)'}`);

      const response = await galleryService.listUserPhotos(userId);

      if (response.success && response.photos) {
        let photosToDisplay = response.photos;

        // En mode lecture seule (consultation par un client), ne montrer que les photos validées
        if (readOnly) {
          photosToDisplay = response.photos.filter(photo => photo.statut === 'validee');
          console.log(`👁️ Mode lecture seule: ${photosToDisplay.length} photos validées sur ${response.photos.length} total`);
        }

        setPhotos(photosToDisplay);
        console.log(`📸 ${photosToDisplay.length} photos chargées depuis l'API`);
      } else {
        setPhotos([]);
        console.log(`📭 Aucune photo trouvée pour userId ${userId}`);
      }
    } catch (error) {
      console.error('❌ Erreur chargement photos:', error);
      setPhotos([]);
      alert('Impossible de charger les photos');
    } finally {
      setLoading(false);
    }
  };

  const ajouterPhoto = async () => {
    if (photos.length >= MAX_PHOTOS) {
      alert(`Vous ne pouvez pas ajouter plus de ${MAX_PHOTOS} photos.`);
      return;
    }

    // Afficher un avertissement avant de permettre l'upload
    const confirmMessage = `⚠️ Important - Règles de la galerie\n\n` +
      `📸 Votre photo sera vérifiée avant publication.\n\n` +
      `❌ INTERDIT :\n` +
      `• Numéros de téléphone\n` +
      `• Adresses email\n` +
      `• Coordonnées personnelles\n\n` +
      `✅ AUTORISÉ :\n` +
      `• Photos de vos réalisations\n` +
      `• Photos professionnelles\n` +
      `• Photos de qualité\n\n` +
      `⏳ Validation : Votre photo sera validée par un administrateur dans les 24-48h.\n\n` +
      `Voulez-vous continuer ?`;

    if (window.confirm(confirmMessage)) {
      // Créer un input file pour sélectionner l'image
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/*';
      input.onchange = async (e: Event) => {
        const target = e.target as HTMLInputElement;
        const file = target.files?.[0];
        if (file) {
          await uploadPhoto(file);
        }
      };
      input.click();
    }
  };

  const uploadPhoto = async (file: File) => {
    try {
      setLoading(true);

      const response = await galleryService.uploadPhoto(file, photos.length);

      if (response.success && response.photo) {
        await chargerPhotos();
        alert('✅ Photo soumise\n\nVotre photo a été envoyée avec succès. Elle sera visible après validation par un administrateur (sous 24-48h).');
        console.log('✅ Photo uploadée et en attente de validation');
      } else {
        alert(`❌ Erreur\n\n${response.message || 'Impossible d\'uploader la photo'}`);
      }
    } catch (error: any) {
      console.error('❌ Erreur upload photo:', error);
      alert('❌ Erreur\n\nUne erreur est survenue lors de l\'envoi de la photo. Veuillez réessayer.');
    } finally {
      setLoading(false);
    }
  };

  const supprimerPhoto = (photoId: number) => {
    console.log('🗑️ supprimerPhoto appelée avec ID:', photoId);

    if (window.confirm('Êtes-vous sûr de vouloir supprimer cette photo ?')) {
      executerSuppression(photoId);
    }
  };

  const executerSuppression = async (photoId: number) => {
    try {
      console.log('🔴 Confirmation suppression, appel API...');
      setLoading(true);

      const response = await galleryService.deletePhoto(photoId);

      console.log('✅ Réponse suppression reçue:', response);

      if (response && (response.success === undefined || response.success === true)) {
        console.log('✅ Succès confirmé, rechargement photos...');
        await chargerPhotos();
        setSelectedPhoto(null);
        alert('✅ Succès\n\n' + (response.message || 'Photo supprimée avec succès'));
      } else {
        console.error('❌ Échec de la suppression:', response);
        alert('❌ Erreur\n\n' + (response.message || 'Impossible de supprimer la photo'));
      }
    } catch (error: any) {
      console.error('❌ Exception lors de la suppression:', error);
      alert('❌ Erreur\n\n' + (error.message || 'Impossible de supprimer la photo'));
    } finally {
      setLoading(false);
    }
  };

  if (!visible) return null;

  return (
    <div className="gallery-modal-overlay" onClick={onClose}>
      <div className="gallery-modal-content" onClick={(e) => e.stopPropagation()}>
        {selectedPhoto ? (
          // Vue plein écran
          <div className="gallery-fullscreen">
            <button
              className="gallery-fullscreen-close"
              onClick={() => setSelectedPhoto(null)}
            >
              <svg width="32" height="32" viewBox="0 0 24 24" fill="currentColor">
                <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
              </svg>
            </button>
            <img
              src={selectedPhoto.image_url}
              alt="Photo en plein écran"
              className="gallery-fullscreen-image"
            />
          </div>
        ) : (
          // Vue galerie normale
          <>
            <div className="gallery-header">
              <h2 className="gallery-header-title">
                {readOnly ? 'Photos du prestataire' : 'Mes Photos'}
              </h2>
              <button className="gallery-close-button" onClick={onClose}>
                <svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
                </svg>
              </button>
            </div>

            <div className="gallery-counter">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                <path d="M22 16V4c0-1.1-.9-2-2-2H8c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2zm-11-4l2.03 2.71L16 11l4 5H8l3-4zM2 6v14c0 1.1.9 2 2 2h14v-2H4V6H2z"/>
              </svg>
              <span className="gallery-counter-text">
                {photos.length} / {MAX_PHOTOS} photos
              </span>
            </div>

            {loading ? (
              <div className="gallery-loading">
                <div className="spinner"></div>
                <p>Chargement...</p>
              </div>
            ) : (
              <div className="gallery-scroll">
                <div className="gallery-grid">
                  {photos.map((photo) => (
                    <div
                      key={photo.id}
                      className="gallery-photo-container"
                      onClick={() => setSelectedPhoto(photo)}
                    >
                      <img
                        src={photo.image_url}
                        alt="Photo galerie"
                        className="gallery-photo"
                      />

                      {/* Badge de statut */}
                      <div
                        className={`gallery-status-badge ${
                          photo.statut === 'validee'
                            ? 'validee'
                            : photo.statut === 'en_attente'
                            ? 'en-attente'
                            : 'refusee'
                        }`}
                      >
                        {photo.statut === 'validee' ? '✓' : photo.statut === 'en_attente' ? '⏳' : '✗'}
                      </div>

                      {!readOnly && (
                        <button
                          className="gallery-delete-button"
                          onClick={(e) => {
                            e.stopPropagation();
                            console.log('🔴🔴🔴 CLIC SUR BOUTON X DANS GRILLE 🔴🔴🔴');
                            console.log('🆔 Photo ID:', photo.id);
                            supprimerPhoto(photo.id);
                          }}
                        >
                          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M12 2C6.47 2 2 6.47 2 12s4.47 10 10 10 10-4.47 10-10S17.53 2 12 2zm5 13.59L15.59 17 12 13.41 8.41 17 7 15.59 10.59 12 7 8.41 8.41 7 12 10.59 15.59 7 17 8.41 13.41 12 17 15.59z"/>
                          </svg>
                        </button>
                      )}
                    </div>
                  ))}

                  {!readOnly && photos.length < MAX_PHOTOS && (
                    <button
                      className="gallery-add-button"
                      onClick={ajouterPhoto}
                    >
                      <svg width="40" height="40" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/>
                      </svg>
                      <span>Ajouter</span>
                    </button>
                  )}
                </div>

                {photos.length === 0 && !loading && (
                  <div className="gallery-empty">
                    <svg width="64" height="64" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M22 16V4c0-1.1-.9-2-2-2H8c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2zm-11-4l2.03 2.71L16 11l4 5H8l3-4zM2 6v14c0 1.1.9 2 2 2h14v-2H4V6H2z"/>
                    </svg>
                    <p className="gallery-empty-text">
                      {readOnly
                        ? "Ce prestataire n'a pas encore ajouté de photos"
                        : 'Aucune photo pour le moment'}
                    </p>
                    {!readOnly && (
                      <p className="gallery-empty-subtext">
                        Appuyez sur le bouton + pour ajouter votre première photo
                      </p>
                    )}
                  </div>
                )}
              </div>
            )}

            <button className="gallery-bottom-button" onClick={onClose}>
              Fermer
            </button>
          </>
        )}
      </div>
    </div>
  );
};

export default GalleryModal;
