import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { isValidPhoneNumber } from 'libphonenumber-js';
import { API_ENDPOINTS } from '../config/api';
import logo from '../assets/logo.png';
import './Inscription.css';

interface Country {
  code: string;
  name: string;
  callingCode: string;
  flag: string;
  // Aliases pour compatibilité
  nom?: string;
  indicatif?: string;
  drapeau?: string;
}

interface Categorie {
  id: number;
  nom: string;
  description: string;
  icone: string;
  pole: string;
}

const ALL_COUNTRIES: Country[] = [
  { code: 'FR', name: 'France', callingCode: '33', flag: '🇫🇷' },
  { code: 'BE', name: 'Belgique', callingCode: '32', flag: '🇧🇪' },
  { code: 'CH', name: 'Suisse', callingCode: '41', flag: '��' },
  { code: 'LU', name: 'Luxembourg', callingCode: '352', flag: '🇱🇺' },
  { code: 'CA', name: 'Canada', callingCode: '1', flag: '🇨�' },
  { code: 'DZ', name: 'Algérie', callingCode: '213', flag: '🇩🇿' },
  { code: 'MA', name: 'Maroc', callingCode: '212', flag: '�🇦' },
  { code: 'TN', name: 'Tunisie', callingCode: '216', flag: '🇹🇳' },
  { code: 'SN', name: 'Sénégal', callingCode: '221', flag: '🇸🇳' },
  { code: 'CI', name: 'Côte d\'Ivoire', callingCode: '225', flag: '🇨🇮' },
  { code: 'CM', name: 'Cameroun', callingCode: '237', flag: '🇨🇲' },
  { code: 'ML', name: 'Mali', callingCode: '223', flag: '🇲🇱' },
  { code: 'BF', name: 'Burkina Faso', callingCode: '226', flag: '🇧🇫' },
  { code: 'NE', name: 'Niger', callingCode: '227', flag: '🇳🇪' },
  { code: 'TG', name: 'Togo', callingCode: '228', flag: '��' },
  { code: 'BJ', name: 'Bénin', callingCode: '229', flag: '🇧🇯' },
  { code: 'MR', name: 'Mauritanie', callingCode: '222', flag: '🇲🇷' },
  { code: 'GA', name: 'Gabon', callingCode: '241', flag: '🇬🇦' },
  { code: 'CG', name: 'Congo-Brazzaville', callingCode: '242', flag: '🇨🇬' },
  { code: 'CD', name: 'RD Congo', callingCode: '243', flag: '🇨�' },
  { code: 'GN', name: 'Guinée', callingCode: '224', flag: '🇬🇳' },
  { code: 'MG', name: 'Madagascar', callingCode: '261', flag: '🇲�' },
  { code: 'HT', name: 'Haïti', callingCode: '509', flag: '🇭🇹' },
  { code: 'RW', name: 'Rwanda', callingCode: '250', flag: '🇷🇼' },
  { code: 'BI', name: 'Burundi', callingCode: '257', flag: '🇧🇮' },
  { code: 'DJ', name: 'Djibouti', callingCode: '253', flag: '🇩🇯' },
  { code: 'KM', name: 'Comores', callingCode: '269', flag: '🇰🇲' },
  { code: 'SC', name: 'Seychelles', callingCode: '248', flag: '🇸🇨' },
  { code: 'MU', name: 'Maurice', callingCode: '230', flag: '🇲🇺' },
  { code: 'VU', name: 'Vanuatu', callingCode: '678', flag: '��' },
  { code: 'NC', name: 'Nouvelle-Calédonie', callingCode: '687', flag: '🇳🇨' },
  { code: 'PF', name: 'Polynésie française', callingCode: '689', flag: '🇵🇫' },
  { code: 'GP', name: 'Guadeloupe', callingCode: '590', flag: '🇬🇵' },
  { code: 'MQ', name: 'Martinique', callingCode: '596', flag: '��' },
];

const CATEGORIES_MOCK: Categorie[] = [
  // Pôle 1: Entretien & Gestion
  { id: 101, nom: 'Ménage et Nettoyage', description: 'Entretien régulier, grand ménage, nettoyage de vitres', icone: '🧹', pole: 'Entretien & Gestion' },
  { id: 102, nom: 'Repassage et Linge', description: 'Repassage à domicile, lessive, pliage', icone: '👔', pole: 'Entretien & Gestion' },
  { id: 103, nom: 'Jardinage & Extérieurs', description: 'Tonte de pelouse, taille de haies, entretien des massifs', icone: '🌱', pole: 'Entretien & Gestion' },
  { id: 104, nom: 'Conciergerie & Gardiennage', description: 'Surveillance temporaire, relevé de courrier', icone: '🛡️', pole: 'Entretien & Gestion' },
  { id: 105, nom: 'Organisation & Rangement', description: 'Home Organising, aide au tri de documents', icone: '📁', pole: 'Entretien & Gestion' },

  // Pôle 2: Bricolage & Dépannage
  { id: 201, nom: 'Petits Travaux', description: 'Montage de meubles, fixation d\'étagères', icone: '🔨', pole: 'Bricolage & Dépannage' },
  { id: 202, nom: 'Plomberie', description: 'Petites fuites, remplacement de joints, débouchage', icone: '🔧', pole: 'Bricolage & Dépannage' },
  { id: 203, nom: 'Électricité', description: 'Raccordement, installation de luminaires', icone: '💡', pole: 'Bricolage & Dépannage' },
  { id: 204, nom: 'Peinture & Rénovation', description: 'Peinture intérieure, retouches murales', icone: '🎨', pole: 'Bricolage & Dépannage' },
  { id: 205, nom: 'Déménagement & Manutention', description: 'Aide au port de charges lourdes', icone: '📦', pole: 'Bricolage & Dépannage' },

  // Pôle 3: Famille & Éducation
  { id: 301, nom: 'Garde d\'Enfants', description: 'Babysitting occasionnel, garde régulière', icone: '👶', pole: 'Famille & Éducation' },
  { id: 302, nom: 'Soutien Scolaire', description: 'Cours particuliers tous niveaux', icone: '📚', pole: 'Famille & Éducation' },
  { id: 303, nom: 'Cours à Domicile', description: 'Cours de langues, musique, coaching', icone: '📖', pole: 'Famille & Éducation' },
  { id: 304, nom: 'Aide aux Devoirs', description: 'Supervision des devoirs et examens', icone: '✏️', pole: 'Famille & Éducation' },

  // Pôle 4: Services Personnels
  { id: 401, nom: 'Beauté & Coiffure', description: 'Coiffure, esthétique à domicile', icone: '💇', pole: 'Services Personnels' },
  { id: 402, nom: 'Sport & Relaxation', description: 'Coaching sportif, yoga, massages', icone: '🏋️', pole: 'Services Personnels' },
  { id: 403, nom: 'Livraison de Proximité', description: 'Livraison de courses, repas', icone: '🛒', pole: 'Services Personnels' },
  { id: 404, nom: 'Couture & Retouches', description: 'Ourlets, réparation de vêtements', icone: '🧵', pole: 'Services Personnels' },

  // Pôle 5: Assistance Numérique
  { id: 501, nom: 'Assistance Informatique', description: 'Installation d\'équipements, dépannage', icone: '💻', pole: 'Assistance Numérique' },
  { id: 502, nom: 'Assistance Administrative', description: 'Aide aux déclarations, formulaires', icone: '📄', pole: 'Assistance Numérique' },
  { id: 503, nom: 'Sécurité & Domotique', description: 'Installation de systèmes de sécurité', icone: '�', pole: 'Assistance Numérique' },

  // Pôle 6: Services Spécialisés
  { id: 601, nom: 'Soins Animaux', description: 'Promenade de chien, Pet-sitting', icone: '🐕', pole: 'Services Spécialisés' },
  { id: 602, nom: 'Chef à Domicile', description: 'Préparation de repas, Batch Cooking', icone: '🍳', pole: 'Services Spécialisés' },
  { id: 603, nom: 'Aide à la Personne', description: 'Assistance aux personnes âgées', icone: '❤️', pole: 'Services Spécialisés' },
  { id: 604, nom: 'Entretien de Véhicules', description: 'Lavage et nettoyage de voiture', icone: '🚗', pole: 'Services Spécialisés' },
];

const Inscription: React.FC = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    prenom: '',
    nom: '',
    email: '',
    telephone: '',
    motDePasse: '',
    confirmMotDePasse: '',
  });
  const [typeUtilisateur, setTypeUtilisateur] = useState<'client' | 'prestataire'>('client');
  const [afficherMotDePasse, setAfficherMotDePasse] = useState(false);
  const [afficherConfirmation, setAfficherConfirmation] = useState(false);
  const [chargement, setChargement] = useState(false);
  const [erreur, setErreur] = useState('');
  const [conditionsAcceptees, setConditionsAcceptees] = useState(false);

  // Photo de profil
  const [photoProfil, setPhotoProfil] = useState<string | null>(null);
  const [photoFile, setPhotoFile] = useState<File | null>(null);

  // Pays
  const [paysSelectionne, setPaysSelectionne] = useState<Country>(ALL_COUNTRIES[0]);
  const [afficherModalPays, setAfficherModalPays] = useState(false);
  const [paysConfirme, setPaysConfirme] = useState(false);
  const [recherchePays, setRecherchePays] = useState('');

  // Catégories
  const [categories] = useState<Categorie[]>(CATEGORIES_MOCK);
  const [categoriesSelectionnees, setCategoriesSelectionnees] = useState<number[]>([]);

  const handlePhotoChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setPhotoFile(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setPhotoProfil(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const confirmerPays = () => {
    setPaysConfirme(true);
    setAfficherModalPays(false);
  };

  const toggleCategorie = (id: number) => {
    setCategoriesSelectionnees(prev =>
      prev.includes(id) ? prev.filter(catId => catId !== id) : [...prev, id]
    );
  };

  const validerFormulaire = () => {
    if (!formData.prenom || !formData.nom || !formData.email || !formData.telephone || !formData.motDePasse) {
      setErreur('Veuillez remplir tous les champs obligatoires');
      return false;
    }

    if (!paysConfirme) {
      setErreur('Veuillez confirmer le pays de votre numéro de téléphone');
      return false;
    }

    // Validation du numéro de téléphone avec libphonenumber-js
    try {
      const numeroComplet = `+${paysSelectionne.callingCode}${formData.telephone}`;
      if (!isValidPhoneNumber(numeroComplet, paysSelectionne.code as any)) {
        setErreur('Le numéro de téléphone n\'est pas valide pour le pays sélectionné');
        return false;
      }
    } catch (error) {
      setErreur('Format de numéro de téléphone invalide');
      return false;
    }

    if (!photoProfil) {
      setErreur('Une photo de profil est obligatoire');
      return false;
    }

    if (typeUtilisateur === 'prestataire' && categoriesSelectionnees.length === 0) {
      setErreur('Veuillez sélectionner au moins une catégorie de service');
      return false;
    }

    if (formData.motDePasse.length < 8) {
      setErreur('Le mot de passe doit contenir au moins 8 caractères');
      return false;
    }

    if (formData.motDePasse !== formData.confirmMotDePasse) {
      setErreur('Les mots de passe ne correspondent pas');
      return false;
    }

    if (!conditionsAcceptees) {
      setErreur('Vous devez accepter les conditions d\'utilisation');
      return false;
    }

    return true;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErreur('');

    if (!validerFormulaire()) return;

    setChargement(true);

    try {
      const formDataToSend = new FormData();
      formDataToSend.append('username', formData.email);
      formDataToSend.append('email', formData.email);
      formDataToSend.append('first_name', formData.prenom);
      formDataToSend.append('last_name', formData.nom);
      formDataToSend.append('phone_number', `+${paysSelectionne.callingCode}${formData.telephone}`);
      formDataToSend.append('country', paysSelectionne.code);
      formDataToSend.append('password', formData.motDePasse);
      formDataToSend.append('password_confirm', formData.confirmMotDePasse);
      formDataToSend.append('user_type', typeUtilisateur === 'prestataire' ? 'provider' : 'client');
      formDataToSend.append('phone_verified', 'true');

      // Photo de profil obligatoire pour tous
      if (photoFile) {
        formDataToSend.append('profile_photo', photoFile);
      }

      if (typeUtilisateur === 'prestataire') {
        categoriesSelectionnees.forEach((catId) => {
          formDataToSend.append('selected_categories', catId.toString());
        });
      }

      const response = await fetch(API_ENDPOINTS.register, {
        method: 'POST',
        body: formDataToSend,
      });

      const data = await response.json();

      if (response.ok) {
        localStorage.setItem('token', data.tokens.access);
        localStorage.setItem('user', JSON.stringify(data.user));
        navigate('/profil');
      } else {
        setErreur(data.error || 'Erreur lors de l\'inscription');
      }
    } catch (error) {
      setErreur('Impossible de se connecter au serveur. Veuillez réessayer.');
    } finally {
      setChargement(false);
    }
  };

  const paysFiltres = ALL_COUNTRIES.filter(pays =>
    pays.name.toLowerCase().includes(recherchePays.toLowerCase()) ||
    pays.callingCode.includes(recherchePays)
  );

  return (
    <div className="inscription-page">
      {/* Panneau gauche - Branding */}
      <div className="inscription-branding">
        <div className="branding-content">
          <div className="logo-section">
            <h1 className="brand-name">AIDOMIZ</h1>
            <p className="brand-tagline">
              Rejoignez la plateforme qui révolutionne les services à la personne
            </p>
          </div>

          <div className="benefits-list">
            <div className="benefit-item">
              <div className="benefit-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
                </svg>
              </div>
              <div className="benefit-text">
                <h3>100% Sécurisé</h3>
                <p>Vos données sont protégées et cryptées</p>
              </div>
            </div>

            <div className="benefit-item">
              <div className="benefit-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                  <polyline points="14 2 14 8 20 8"></polyline>
                  <line x1="16" y1="13" x2="8" y2="13"></line>
                  <line x1="16" y1="17" x2="8" y2="17"></line>
                </svg>
              </div>
              <div className="benefit-text">
                <h3>Inscription gratuite</h3>
                <p>Créez votre compte sans frais cachés</p>
              </div>
            </div>

            <div className="benefit-item">
              <div className="benefit-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
                  <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
                </svg>
              </div>
              <div className="benefit-text">
                <h3>Notifications instantanées</h3>
                <p>Soyez informé en temps réel des opportunités</p>
              </div>
            </div>

            <div className="benefit-item">
              <div className="benefit-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <circle cx="12" cy="12" r="3"></circle>
                  <path d="M12 1v6m0 6v6m9-9h-6m-6 0H3"></path>
                </svg>
              </div>
              <div className="benefit-text">
                <h3>Géolocalisation intelligente</h3>
                <p>Trouvez ou proposez des services près de chez vous</p>
              </div>
            </div>

            <div className="benefit-item">
              <div className="benefit-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                </svg>
              </div>
              <div className="benefit-text">
                <h3>Messagerie intégrée</h3>
                <p>Communiquez facilement avec vos clients ou prestataires</p>
              </div>
            </div>

            <div className="benefit-item">
              <div className="benefit-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                </svg>
              </div>
              <div className="benefit-text">
                <h3>Système d'évaluation</h3>
                <p>Consultez et laissez des avis pour assurer la qualité</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Panneau droit - Formulaire */}
      <div className="inscription-form-panel">
        <div className="form-container">
          <div className="form-header">
            <div className="logo-container">
              <img src={logo} alt="AIDMOIZ Logo" className="logo-image" />
            </div>
            <h2>Créer un compte</h2>
            <p>Rejoignez AIDOMIZ en quelques minutes</p>
          </div>

          <form onSubmit={handleSubmit} className="inscription-form">
            {erreur && (
              <div className="error-message">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <circle cx="12" cy="12" r="10"></circle>
                  <line x1="12" y1="8" x2="12" y2="12"></line>
                  <line x1="12" y1="16" x2="12.01" y2="16"></line>
                </svg>
                <span>{erreur}</span>
              </div>
            )}

            {/* Type d'utilisateur */}
            <div className="user-type-section">
              <label className="section-title">Je suis :</label>
              <div className="user-type-selector">
                <button
                  type="button"
                  className={`type-btn ${typeUtilisateur === 'client' ? 'active' : ''}`}
                  onClick={() => setTypeUtilisateur('client')}
                >
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                    <circle cx="12" cy="7" r="4"></circle>
                  </svg>
                  <div>
                    <strong>Client</strong>
                    <span>Je recherche des services</span>
                  </div>
                </button>

                <button
                  type="button"
                  className={`type-btn ${typeUtilisateur === 'prestataire' ? 'active' : ''}`}
                  onClick={() => setTypeUtilisateur('prestataire')}
                >
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <rect x="2" y="7" width="20" height="14" rx="2" ry="2"></rect>
                    <path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"></path>
                  </svg>
                  <div>
                    <strong>Prestataire</strong>
                    <span>Je propose mes services</span>
                  </div>
                </button>
              </div>
            </div>

            {/* Photo de profil */}
            <div className="photo-section">
              <label>Photo de profil {typeUtilisateur === 'prestataire' ? '*' : '(optionnel)'}</label>
              <p className="photo-subtitle">
                {typeUtilisateur === 'prestataire'
                  ? 'Ajoutez une photo professionnelle pour votre profil'
                  : 'Ajoutez une photo pour personnaliser votre profil'}
              </p>
              <div className="photo-upload-container">
                <input
                  type="file"
                  id="photo-upload"
                  accept="image/*"
                  onChange={handlePhotoChange}
                  style={{ display: 'none' }}
                />
                <label htmlFor="photo-upload" className="photo-upload-label">
                  {photoProfil ? (
                    <div className="photo-preview-wrapper">
                      <img src={photoProfil} alt="Profil" className="photo-preview" />
                      <div className="photo-edit-overlay">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                          <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path>
                          <circle cx="12" cy="13" r="4"></circle>
                        </svg>
                      </div>
                    </div>
                  ) : (
                    <div className="photo-placeholder">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path>
                        <circle cx="12" cy="13" r="4"></circle>
                      </svg>
                      <span>Ajouter une photo</span>
                    </div>
                  )}
                </label>
              </div>
            </div>

            {/* Catégories pour prestataires */}
            {typeUtilisateur === 'prestataire' && (
              <div className="categories-section">
                <label>Catégories de services *</label>
                <p className="categories-subtitle">Sélectionnez les services que vous proposez</p>
                <div className="categories-grid">
                  {categories.map((cat) => (
                    <div
                      key={cat.id}
                      className={`category-card ${categoriesSelectionnees.includes(cat.id) ? 'selected' : ''}`}
                      onClick={() => toggleCategorie(cat.id)}
                    >
                      <div className="category-header">
                        <span className="category-icon">{cat.icone}</span>
                        {categoriesSelectionnees.includes(cat.id) && (
                          <div className="check-icon">✓</div>
                        )}
                      </div>
                      <h4>{cat.nom}</h4>
                      <p>{cat.description}</p>
                    </div>
                  ))}
                </div>
                {categoriesSelectionnees.length > 0 && (
                  <p className="categories-count">{categoriesSelectionnees.length} catégorie(s) sélectionnée(s)</p>
                )}
              </div>
            )}

            {/* Prénom & Nom */}
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="prenom">Prénom *</label>
                <input
                  id="prenom"
                  type="text"
                  value={formData.prenom}
                  onChange={(e) => setFormData({ ...formData, prenom: e.target.value })}
                  placeholder="Jean"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="nom">Nom *</label>
                <input
                  id="nom"
                  type="text"
                  value={formData.nom}
                  onChange={(e) => setFormData({ ...formData, nom: e.target.value })}
                  placeholder="Dupont"
                  required
                />
              </div>
            </div>

            {/* Email */}
            <div className="form-group">
              <label htmlFor="email">Adresse email *</label>
              <input
                id="email"
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                placeholder="jean.dupont@email.com"
                required
                autoComplete="email"
              />
            </div>

            {/* Téléphone avec sélecteur de pays */}
            <div className="form-group">
              <div className="label-with-badge">
                <label htmlFor="telephone">Téléphone *</label>
                {paysConfirme && (
                  <div className="confirmed-badge">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                      <polyline points="22 4 12 14.01 9 11.01"></polyline>
                    </svg>
                    <span>Pays confirmé</span>
                  </div>
                )}
              </div>
              <div className="phone-input-container">
                <button
                  type="button"
                  className={`country-selector ${!paysConfirme ? 'unconfirmed' : ''}`}
                  onClick={() => setAfficherModalPays(true)}
                >
                  <span className="country-flag">{paysSelectionne.flag}</span>
                  <span>+{paysSelectionne.callingCode}</span>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <polyline points="6 9 12 15 18 9"></polyline>
                  </svg>
                </button>
                <input
                  id="telephone"
                  type="tel"
                  value={formData.telephone}
                  onChange={(e) => setFormData({ ...formData, telephone: e.target.value })}
                  placeholder="6 12 34 56 78"
                  required
                />
              </div>
              {!paysConfirme && (
                <p className="warning-text">⚠️ Veuillez confirmer le pays de votre numéro</p>
              )}
            </div>

            {/* Mot de passe */}
            <div className="form-group">
              <label htmlFor="password">Mot de passe *</label>
              <div className="password-input-wrapper">
                <input
                  id="password"
                  type={afficherMotDePasse ? 'text' : 'password'}
                  value={formData.motDePasse}
                  onChange={(e) => setFormData({ ...formData, motDePasse: e.target.value })}
                  placeholder="Minimum 8 caractères"
                  required
                  autoComplete="new-password"
                />
                <button
                  type="button"
                  className="toggle-password-btn"
                  onClick={() => setAfficherMotDePasse(!afficherMotDePasse)}
                >
                  {afficherMotDePasse ? (
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path>
                      <line x1="1" y1="1" x2="23" y2="23"></line>
                    </svg>
                  ) : (
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                      <circle cx="12" cy="12" r="3"></circle>
                    </svg>
                  )}
                </button>
              </div>
            </div>

            {/* Confirmation mot de passe */}
            <div className="form-group">
              <label htmlFor="confirm-password">Confirmer le mot de passe *</label>
              <div className="password-input-wrapper">
                <input
                  id="confirm-password"
                  type={afficherConfirmation ? 'text' : 'password'}
                  value={formData.confirmMotDePasse}
                  onChange={(e) => setFormData({ ...formData, confirmMotDePasse: e.target.value })}
                  placeholder="Retapez votre mot de passe"
                  required
                  autoComplete="new-password"
                />
                <button
                  type="button"
                  className="toggle-password-btn"
                  onClick={() => setAfficherConfirmation(!afficherConfirmation)}
                >
                  {afficherConfirmation ? (
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path>
                      <line x1="1" y1="1" x2="23" y2="23"></line>
                    </svg>
                  ) : (
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                      <circle cx="12" cy="12" r="3"></circle>
                    </svg>
                  )}
                </button>
              </div>
            </div>

            {/* Conditions */}
            <div className="terms-acceptance">
              <label className="checkbox-label">
                <input
                  type="checkbox"
                  checked={conditionsAcceptees}
                  onChange={(e) => setConditionsAcceptees(e.target.checked)}
                  required
                />
                <span>
                  J'accepte les{' '}
                  <a href="/conditions" target="_blank" rel="noopener noreferrer">
                    conditions d'utilisation
                  </a>
                  {' '}et la{' '}
                  <a href="/confidentialite" target="_blank" rel="noopener noreferrer">
                    politique de confidentialité
                  </a>
                </span>
              </label>
            </div>

            {/* Bouton d'inscription */}
            <button type="submit" className="submit-btn" disabled={chargement}>
              {chargement ? (
                <>
                  <span className="spinner"></span>
                  Inscription en cours...
                </>
              ) : (
                'Créer mon compte'
              )}
            </button>

            <div className="divider">
              <span>ou</span>
            </div>

            <div className="login-section">
              <p>Vous avez déjà un compte ?</p>
              <button
                type="button"
                className="login-btn"
                onClick={() => navigate('/connexion')}
              >
                Se connecter
              </button>
            </div>
          </form>

          <div className="footer-links">
            <a href="/conditions">Conditions d'utilisation</a>
            <span>•</span>
            <a href="/confidentialite">Politique de confidentialité</a>
            <span>•</span>
            <a href="/aide">Centre d'aide</a>
          </div>
        </div>
      </div>

      {/* Modal de sélection de pays */}
      {afficherModalPays && (
        <div className="modal-overlay" onClick={() => setAfficherModalPays(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Sélectionner un pays</h3>
              <button onClick={() => setAfficherModalPays(false)}>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </button>
            </div>

            <div className="search-container">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="11" cy="11" r="8"></circle>
                <path d="m21 21-4.35-4.35"></path>
              </svg>
              <input
                type="text"
                placeholder="Rechercher un pays..."
                value={recherchePays}
                onChange={(e) => setRecherchePays(e.target.value)}
              />
            </div>

            <div className="countries-list">
              {paysFiltres.map((pays) => (
                <div
                  key={pays.code}
                  className={`country-item ${paysSelectionne.code === pays.code ? 'selected' : ''}`}
                  onClick={() => setPaysSelectionne(pays)}
                >
                  <span className="country-flag">{pays.flag}</span>
                  <div className="country-info">
                    <span className="country-name">{pays.name}</span>
                    <span className="country-code">+{pays.callingCode}</span>
                  </div>
                  {paysSelectionne.code === pays.code && (
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <polyline points="20 6 9 17 4 12"></polyline>
                    </svg>
                  )}
                </div>
              ))}
            </div>

            <button className="confirm-btn" onClick={confirmerPays}>
              Confirmer le pays
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default Inscription;
