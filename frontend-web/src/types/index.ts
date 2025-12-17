export type RoleUtilisateur = 'client' | 'prestataire' | 'admin';

export interface Country {
  name: string;
  code: string;
  callingCode: string;
  flag: string;
}

export interface Categorie {
  id: number;
  nom: string;
  description: string;
  icone: string;
  pole: string;
}

export interface RegisterData {
  first_name: string;
  last_name: string;
  email: string;
  telephone: string;
  password: string;
  role: RoleUtilisateur;
  photo_profil?: File;
  categories?: number[];
}

export interface LoginData {
  email: string;
  password: string;
}

export interface User {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
  telephone: string;
  role: RoleUtilisateur;
  photo_profil?: string;
}
