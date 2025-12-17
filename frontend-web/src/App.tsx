import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Connexion from './pages/Connexion';
import Inscription from './pages/Inscription';
import Profil from './pages/Profil';
import Recherche from './pages/Recherche';
import Reservations from './pages/Reservations';
import Messages from './pages/Messages';
import Conversation from './pages/Conversation';
import DetailPrestataire from './pages/DetailPrestataire';
import DetailService from './pages/DetailService';
import FluxReservation from './pages/FluxReservation';
import MaBoutique from './pages/MaBoutique';
import Boutique from './pages/Boutique';
import PaiementBoutique from './pages/PaiementBoutique';
import HistoriquePaiements from './pages/HistoriquePaiements';
import Securite from './pages/Securite';
import AideSupport from './pages/AideSupport';
import APropos from './pages/APropos';
import Don from './pages/Don';
import GestionRetraits from './pages/GestionRetraits';
import ValidationPhotos from './pages/ValidationPhotos';
import SelectionLocalisation from './pages/SelectionLocalisation';
import VerificationSMS from './pages/VerificationSMS';
import MesAdresses from './pages/MesAdresses';
import AdminUtilisateurs from './pages/AdminUtilisateurs';
import AdminConversations from './pages/AdminConversations';
import AdminConversationsUtilisateur from './pages/AdminConversationsUtilisateur';
import AdminVoirConversation from './pages/AdminVoirConversation';
import './App.css';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/inscription" replace />} />
        <Route path="/connexion" element={<Connexion />} />
        <Route path="/inscription" element={<Inscription />} />
        
        {/* Pages principales - comme dans la version mobile */}
        <Route path="/profil" element={<Profil />} />
        <Route path="/recherche" element={<Recherche />} />
        <Route path="/reservations" element={<Reservations />} />
        <Route path="/messages" element={<Messages />} />
        <Route path="/conversation/:userId" element={<Conversation />} />
        
        {/* Détails */}
        <Route path="/prestataire/:id" element={<DetailPrestataire />} />
        <Route path="/service/:id" element={<DetailService />} />
        
        {/* Réservation et paiement */}
        <Route path="/reserver/:prestataireId" element={<FluxReservation />} />
        <Route path="/boutique" element={<Boutique />} />
        <Route path="/ma-boutique" element={<MaBoutique />} />
        <Route path="/paiement-boutique" element={<PaiementBoutique />} />
        <Route path="/historique-paiements" element={<HistoriquePaiements />} />
        
        {/* Paramètres et support */}
        <Route path="/securite" element={<Securite />} />
        <Route path="/mes-adresses" element={<MesAdresses />} />
        <Route path="/aide-support" element={<AideSupport />} />
        <Route path="/a-propos" element={<APropos />} />
        <Route path="/don" element={<Don />} />
        
        {/* Fonctionnalités avancées */}
        <Route path="/gestion-retraits" element={<GestionRetraits />} />
        <Route path="/validation-photos" element={<ValidationPhotos />} />
        <Route path="/selection-localisation" element={<SelectionLocalisation />} />
        <Route path="/verification-sms" element={<VerificationSMS />} />
        
        {/* Admin */}
        <Route path="/admin/utilisateurs" element={<AdminUtilisateurs />} />
        <Route path="/admin/conversations" element={<AdminConversations />} />
        <Route path="/admin/utilisateur/:userId/conversations" element={<AdminConversationsUtilisateur />} />
        <Route path="/admin/conversation/:conversationId" element={<AdminVoirConversation />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
