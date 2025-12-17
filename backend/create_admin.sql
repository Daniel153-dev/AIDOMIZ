-- Script SQL pour définir un utilisateur comme administrateur
-- Remplacez 'EMAIL_DE_L_UTILISATEUR' par l'email de l'utilisateur

-- Méthode 1: Définir un utilisateur existant comme admin (par email)
UPDATE auth_utilisateur 
SET is_staff = TRUE, is_superuser = TRUE 
WHERE email = 'prestation237@gmail.com';

-- Méthode 2: Définir un utilisateur existant comme admin (par ID)
-- UPDATE auth_utilisateur 
-- SET is_staff = TRUE, is_superuser = TRUE 
-- WHERE id = 1;

-- Méthode 3: Créer un nouvel utilisateur administrateur
-- INSERT INTO auth_utilisateur (
--     email, username, password, first_name, last_name, 
--     phone_number, user_type, is_active, is_staff, is_superuser, 
--     date_joined, last_login
-- ) VALUES (
--     'admin@prestation.com',
--     'admin',
--     'pbkdf2_sha256$600000$...',  -- Utiliser Django pour générer le hash du mot de passe
--     'Admin',
--     'Système',
--     '+237000000000',
--     'client',
--     TRUE,
--     TRUE,
--     TRUE,
--     NOW(),
--     NULL
-- );

-- Vérifier les administrateurs
SELECT id, email, username, first_name, last_name, is_staff, is_superuser
FROM auth_utilisateur
WHERE is_staff = TRUE;
