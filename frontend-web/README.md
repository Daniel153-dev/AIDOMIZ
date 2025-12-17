# Frontend Web - Mandjelèt

Version web moderne de la plateforme Mandjelèt, développée avec React + TypeScript + Vite.

## 🎨 Design

- **Design web adaptatif** : Mise en page 2 colonnes sur grand écran, responsive sur mobile
- **Thème sombre moderne** : Fond #1C1C1C, éléments #2A2A2A, accent cyan #00BFFF
- **Illustrations animées** : Colonnes d'illustration avec dégradés et animations
- **Navigation fluide** : React Router pour une expérience SPA

## 📦 Technologies

- **React 18** : Framework UI
- **TypeScript** : Typage statique
- **Vite 7.2.2** : Build tool ultra-rapide avec HMR
- **React Router DOM** : Routing côté client
- **Axios** : Client HTTP
- **Stripe** : Intégration de paiement

## 🚀 Démarrage

```bash
# Installation des dépendances
npm install

# Lancer le serveur de développement
npm run dev

# Build pour production
npm run build

# Preview du build
npm run preview
```

Le serveur de développement se lance sur **http://localhost:5173/**

## 📁 Structure

```
frontend-web/
├── src/
│   ├── config/
│   │   ├── api.ts          # Configuration API et endpoints
│   │   └── theme.ts        # Constantes de thème
│   ├── types/
│   │   └── index.ts        # Types TypeScript
│   ├── pages/
│   │   ├── Inscription.tsx # Page d'inscription
│   │   ├── Connexion.tsx   # Page de connexion
│   │   └── Dashboard.tsx   # Tableau de bord
│   ├── App.tsx             # Composant principal avec routing
│   └── main.tsx            # Point d'entrée
└── package.json
```

## 🎯 Pages

### Inscription (`/inscription`)
- Formulaire complet : photo, type, pays, catégories
- Design 2 colonnes : formulaire + illustration

### Connexion (`/connexion`)
- Authentification par email/mot de passe
- Design 2 colonnes : formulaire + illustration

### Dashboard (`/dashboard`)
- Tableau de bord après connexion
- Header avec navigation et déconnexion
- Statistiques et services populaires

## 🔧 Configuration

**API Backend** : Configuré dans `src/config/api.ts`
```typescript
export const API_BASE_URL = 'http://192.168.1.101:8000';
```

**Thème** : Couleurs dans `src/config/theme.ts`
```typescript
colors: {
  primary: '#00BFFF',      // Cyan bleu
  background: '#1C1C1C',   // Noir doux
  surface: '#2A2A2A',      // Gris foncé
}
```

## 📱 Responsive

- **Desktop (>1024px)** : Layout 2 colonnes avec illustrations
- **Tablet (768-1024px)** : Single colonne, illustrations cachées
- **Mobile (<768px)** : Design optimisé mobile

## 🌐 Différences avec la version mobile

| Feature | Mobile (React Native) | Web (React) |
|---------|----------------------|-------------|
| Framework | React Native + Expo | React + Vite |
| Navigation | React Navigation | React Router |
| Layout | Single column | Responsive 2-column |

## 📄 License

Propriétaire - Mandjelèt © 2025
