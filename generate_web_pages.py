#!/usr/bin/env python3
"""
Script pour générer automatiquement les pages web à partir des écrans mobiles
Convertit les composants React Native en React Web avec le thème sombre
"""

import os
import re
from pathlib import Path

# Chemins
MOBILE_SCREENS_PATH = Path("frontend/screens")
WEB_PAGES_PATH = Path("frontend-web/src/pages")

# Mapping des écrans mobiles vers les pages web
SCREENS_TO_PAGES = {
    "EcranProfil.tsx": "Profil.tsx",
    "EcranRecherche.tsx": "Recherche.tsx",
    "EcranReservations.tsx": "Reservations.tsx",
    "EcranMessages.tsx": "Messages.tsx",
    "EcranConversation.tsx": "Conversation.tsx",
    "EcranDetailPrestataire.tsx": "DetailPrestataire.tsx",
    "EcranDetailService.tsx": "DetailService.tsx",
    "EcranFluxReservation.tsx": "FluxReservation.tsx",
    "EcranMaBoutique.tsx": "MaBoutique.tsx",
    "EcranBoutique.tsx": "Boutique.tsx",
    "EcranPaiementBoutique.tsx": "PaiementBoutique.tsx",
    "EcranHistoriquePaiements.tsx": "HistoriquePaiements.tsx",
    "EcranSecurite.tsx": "Securite.tsx",
    "EcranAideSupport.tsx": "AideSupport.tsx",
    "EcranAPropos.tsx": "APropos.tsx",
    "EcranDon.tsx": "Don.tsx",
    "EcranGestionRetraits.tsx": "GestionRetraits.tsx",
    "EcranValidationPhotos.tsx": "ValidationPhotos.tsx",
    "EcranSelectionLocalisation.tsx": "SelectionLocalisation.tsx",
    "auth/EcranVerificationSMS.tsx": "VerificationSMS.tsx",
    "EcranAdminUtilisateurs.tsx": "AdminUtilisateurs.tsx",
    "EcranAdminConversations.tsx": "AdminConversations.tsx",
}

# Template de base pour une page web
WEB_PAGE_TEMPLATE = """import React, {{ useState, useEffect }} from 'react';
import {{ useNavigate }} from 'react-router-dom';
import {{ API_ENDPOINTS }} from '../config/api';
import './{css_file}';

interface Props {{
  // À définir selon les besoins
}}

const {component_name}: React.FC<Props> = () => {{
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  useEffect(() => {{
    // Initialisation
  }}, []);

  return (
    <div className="{page_class}">
      <div className="page-container">
        <div className="page-header">
          <h1>{page_title}</h1>
          <p>{page_description}</p>
        </div>

        <div className="page-content">
          {/* Contenu de la page */}
          <p>Page en construction...</p>
        </div>
      </div>
    </div>
  );
}};

export default {component_name};
"""

# Template CSS de base avec thème sombre
CSS_TEMPLATE = """/* === PAGE: {page_name} === */
.{page_class} {{
  min-height: 100vh;
  background-color: #1C1C1C;
  color: #FFFFFF;
}}

.page-container {{
  max-width: 1400px;
  margin: 0 auto;
  padding: 40px 24px;
}}

.page-header {{
  margin-bottom: 40px;
  text-align: center;
}}

.page-header h1 {{
  font-size: 36px;
  font-weight: 800;
  color: #FFFFFF;
  margin-bottom: 12px;
}}

.page-header p {{
  font-size: 16px;
  color: #B0B0B0;
  line-height: 1.5;
}}

.page-content {{
  background-color: #2A2A2A;
  border-radius: 16px;
  padding: 32px;
  min-height: 400px;
}}

/* === COMPOSANTS COMMUNS === */
.btn {{
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  border: none;
}}

.btn-primary {{
  background-color: #00BFFF;
  color: #FFFFFF;
}}

.btn-primary:hover {{
  background-color: #0099CC;
}}

.btn-secondary {{
  background-color: #3A3A3A;
  color: #FFFFFF;
}}

.btn-secondary:hover {{
  background-color: #4A4A4A;
}}

.input-field {{
  width: 100%;
  padding: 12px 16px;
  border: 2px solid #3A3A3A;
  border-radius: 8px;
  background-color: #1C1C1C;
  color: #FFFFFF;
  font-size: 16px;
}}

.input-field:focus {{
  outline: none;
  border-color: #00BFFF;
}}

.card {{
  background-color: #2A2A2A;
  border-radius: 12px;
  padding: 24px;
  border: 1px solid #3A3A3A;
}}

.card:hover {{
  border-color: #00BFFF;
}}
"""

def convert_mobile_to_web(mobile_path: Path, web_path: Path, page_name: str):
    """
    Convertit un écran mobile en page web
    """
    try:
        # Lire le fichier mobile
        if not mobile_path.exists():
            print(f"❌ Fichier mobile non trouvé: {mobile_path}")
            return False

        print(f"📱 Lecture de {mobile_path.name}...")
        
        # Extraire les informations du fichier mobile
        with open(mobile_path, 'r', encoding='utf-8') as f:
            mobile_content = f.read()
        
        # Extraire le titre et la description (chercher dans les premiers commentaires ou textes)
        title_match = re.search(r'title.*?[\'"`]([^\'"`]+)[\'"`]', mobile_content, re.IGNORECASE)
        page_title = title_match.group(1) if title_match else page_name.replace('.tsx', '')
        
        # Générer le nom du composant
        component_name = page_name.replace('.tsx', '')
        css_file = component_name + '.css'
        page_class = component_name.lower() + '-page'
        
        # Générer la description
        page_description = f"Gérez {component_name.lower()}"
        
        # Créer le contenu de la page web
        web_content = WEB_PAGE_TEMPLATE.format(
            component_name=component_name,
            css_file=css_file,
            page_class=page_class,
            page_title=page_title,
            page_description=page_description
        )
        
        # Créer le contenu CSS
        css_content = CSS_TEMPLATE.format(
            page_name=component_name,
            page_class=page_class
        )
        
        # Écrire les fichiers
        web_file_path = web_path / page_name
        css_file_path = web_path / css_file
        
        with open(web_file_path, 'w', encoding='utf-8') as f:
            f.write(web_content)
        
        with open(css_file_path, 'w', encoding='utf-8') as f:
            f.write(css_content)
        
        print(f"✅ Créé: {page_name} + {css_file}")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la conversion de {page_name}: {e}")
        return False

def main():
    """
    Fonction principale
    """
    print("=" * 60)
    print("🚀 GÉNÉRATION DES PAGES WEB À PARTIR DES ÉCRANS MOBILES")
    print("=" * 60)
    print()
    
    # Créer le dossier pages s'il n'existe pas
    WEB_PAGES_PATH.mkdir(parents=True, exist_ok=True)
    
    success_count = 0
    total_count = len(SCREENS_TO_PAGES)
    
    # Convertir chaque écran
    for mobile_screen, web_page in SCREENS_TO_PAGES.items():
        mobile_path = MOBILE_SCREENS_PATH / mobile_screen
        
        if convert_mobile_to_web(mobile_path, WEB_PAGES_PATH, web_page):
            success_count += 1
        
        print()
    
    # Résumé
    print("=" * 60)
    print(f"✨ TERMINÉ: {success_count}/{total_count} pages créées avec succès")
    print("=" * 60)
    print()
    print("📝 Prochaines étapes:")
    print("1. Vérifiez les pages générées dans frontend-web/src/pages/")
    print("2. Ajoutez les routes dans App.tsx")
    print("3. Personnalisez chaque page selon vos besoins")
    print("4. Ajoutez la logique métier et les appels API")
    print()

if __name__ == "__main__":
    main()
