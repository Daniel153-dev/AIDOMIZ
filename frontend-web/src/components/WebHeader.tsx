import React, { useState, useEffect } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Search, Store, MessageCircle, Users } from 'lucide-react';
import './WebHeader.css';
import { API_ENDPOINTS } from '../config/api';

interface User {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
  user_type: 'client' | 'provider' | 'admin';
  profile_picture?: string;
  is_staff?: boolean;
}

const WebHeader: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    loadUserProfile();
  }, []);

  const loadUserProfile = async () => {
    try {
      const token = localStorage.getItem('token');
      if (!token) return;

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
    }
  };

  const handleLogout = () => {
    localStorage.clear();
    navigate('/');
  };

  const isActive = (path: string) => location.pathname === path;

  if (!user) return null;

  return (
    <header className="web-header">
      <div className="header-container">
        <div className="header-left">
          <Link to="/" className="logo">
            <span className="logo-icon">🔷</span>
            <span className="logo-text">AIDOMIZ</span>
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
  );
};

export default WebHeader;
