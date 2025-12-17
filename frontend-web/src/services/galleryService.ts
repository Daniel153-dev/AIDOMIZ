import { API_BASE_URL } from '../config/api';

export interface PhotoGallery {
  id: number;
  provider_id: number;
  provider_name: string;
  provider_email: string;
  image: string;
  image_url: string;
  order: number;
  statut: 'en_attente' | 'validee' | 'refusee';
  statut_display: string;
  motif_refus?: string;
  validee_par?: number;
  validee_par_nom?: string;
  date_validation?: string;
  uploaded_at: string;
  updated_at: string;
}

export interface GalleryResponse {
  success: boolean;
  message?: string;
  photo?: PhotoGallery;
  photos?: PhotoGallery[];
  count?: number;
  max_photos?: number;
  can_add_more?: boolean;
  errors?: any;
}

/**
 * Service pour gérer la galerie de photos des prestataires - VERSION WEB
 */
class GalleryService {
  private getToken(): string | null {
    return localStorage.getItem('token');
  }

  private getHeaders(): HeadersInit {
    const token = this.getToken();
    return {
      'Authorization': token ? `Bearer ${token}` : '',
    };
  }

  /**
   * Upload une photo pour le prestataire connecté
   * @param file - File object de l'image à uploader
   * @param order - Position dans la galerie (0-8)
   */
  async uploadPhoto(file: File, order: number = 0): Promise<GalleryResponse> {
    try {
      const formData = new FormData();
      formData.append('image', file);
      formData.append('order', order.toString());

      console.log('📤 Upload photo avec order:', order);
      console.log('📤 File:', file.name, file.type, file.size);

      const token = this.getToken();
      console.log('🔑 Token présent:', !!token);
      
      const headers: HeadersInit = {};
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }
      // Note: Ne PAS définir Content-Type pour FormData, le navigateur le fait automatiquement

      const url = `${API_BASE_URL}/api/v1/gallery/upload/`;
      console.log('🌐 URL upload:', url);

      const response = await fetch(url, {
        method: 'POST',
        headers: headers,
        body: formData,
      });

      console.log('📥 Response status:', response.status);
      const data = await response.json();
      console.log('📥 Response data:', data);

      if (!response.ok) {
        throw new Error(data.message || data.detail || 'Erreur lors de l\'upload');
      }

      console.log('✅ Photo uploadée:', data);
      return data;
    } catch (error: any) {
      console.error('❌ Erreur upload photo complète:', error);
      console.error('❌ Message:', error.message);
      throw error;
    }
  }

  /**
   * Liste les photos d'un prestataire
   * @param userId - ID du prestataire
   */
  async listUserPhotos(userId: number): Promise<GalleryResponse> {
    try {
      console.log('📥 Chargement photos pour userId:', userId);

      const response = await fetch(`${API_BASE_URL}/api/v1/gallery/list/${userId}/`, {
        method: 'GET',
        headers: {
          ...this.getHeaders(),
          'Content-Type': 'application/json',
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'Erreur lors du chargement');
      }

      console.log(`✅ ${data.count} photos chargées pour userId ${userId}`);
      return data;
    } catch (error: any) {
      console.error('❌ Erreur liste photos:', error);
      throw error;
    }
  }

  /**
   * Liste les photos du prestataire connecté
   */
  async getMyPhotos(): Promise<GalleryResponse> {
    try {
      console.log('📥 Chargement de mes photos');

      const response = await fetch(`${API_BASE_URL}/api/v1/gallery/my-photos/`, {
        method: 'GET',
        headers: {
          ...this.getHeaders(),
          'Content-Type': 'application/json',
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'Erreur lors du chargement');
      }

      console.log(`✅ ${data.count} de mes photos chargées`);
      return data;
    } catch (error: any) {
      console.error('❌ Erreur mes photos:', error);
      throw error;
    }
  }

  /**
   * Supprime une photo
   * @param photoId - ID de la photo à supprimer
   */
  async deletePhoto(photoId: number): Promise<GalleryResponse> {
    console.log('🗑️ SUPPRESSION PHOTO APPELÉE');
    console.log('🗑️ Photo ID:', photoId);

    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/gallery/delete/${photoId}/`, {
        method: 'DELETE',
        headers: {
          ...this.getHeaders(),
          'Content-Type': 'application/json',
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'Erreur lors de la suppression');
      }

      console.log('✅ Photo supprimée avec succès');
      return data;
    } catch (error: any) {
      console.error('❌ Erreur suppression photo:', error);
      throw error;
    }
  }

  /**
   * ADMIN: Récupérer toutes les photos en attente de validation
   */
  async getPhotosEnAttente(): Promise<GalleryResponse> {
    try {
      console.log('📥 Récupération photos en attente (admin)');

      const response = await fetch(`${API_BASE_URL}/api/v1/gallery/admin/pending/`, {
        method: 'GET',
        headers: {
          ...this.getHeaders(),
          'Content-Type': 'application/json',
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'Erreur lors du chargement');
      }

      console.log(`✅ ${data.count || 0} photos en attente récupérées`);
      return data;
    } catch (error: any) {
      console.error('❌ Erreur récupération photos en attente:', error);
      throw error;
    }
  }

  /**
   * ADMIN: Valider une photo
   */
  async validerPhoto(photoId: number): Promise<GalleryResponse> {
    try {
      console.log('✅ Validation photo ID:', photoId);

      const response = await fetch(`${API_BASE_URL}/api/v1/gallery/${photoId}/admin/valider/`, {
        method: 'POST',
        headers: {
          ...this.getHeaders(),
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({}),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'Erreur lors de la validation');
      }

      console.log('✅ Photo validée avec succès');
      return data;
    } catch (error: any) {
      console.error('❌ Erreur validation photo:', error);
      throw error;
    }
  }

  /**
   * ADMIN: Refuser une photo
   */
  async refuserPhoto(photoId: number, motif: string): Promise<GalleryResponse> {
    console.log('🚨 REFUSER PHOTO APPELÉE');
    console.log('🔴 Photo ID:', photoId);
    console.log('🔴 Motif:', motif);

    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/gallery/${photoId}/admin/refuser/`, {
        method: 'POST',
        headers: {
          ...this.getHeaders(),
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ motif }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'Erreur lors du refus');
      }

      console.log('✅ Photo refusée avec succès');
      return data;
    } catch (error: any) {
      console.error('❌ Erreur refus photo:', error);
      throw error;
    }
  }
}

export default new GalleryService();
