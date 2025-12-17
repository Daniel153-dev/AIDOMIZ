@echo off
REM Script de démarrage pour AIDOMIZ - Tous les services
REM ====================================================

echo.
echo ========================================
echo AIDOMIZ - Démarrage des services
echo ========================================
echo.

REM Variables
setlocal enabledelayedexpansion

REM Couleurs (pour PowerShell)
set "GREEN=[92m"
set "YELLOW=[93m"
set "RESET=[0m"

echo %YELLOW%1. Démarrage du Backend Django...%RESET%
start "Backend Django" cmd /k "cd /d d:\PROJECTS\AIDOMIZ\backend && venv\Scripts\activate.ps1; set DJANGO_SETTINGS_MODULE=config.settings; python manage.py migrate; python manage.py runserver 0.0.0.0:8000"

echo %YELLOW%2. Démarrage du Frontend Mobile (Expo)...%RESET%
timeout /t 3 /nobreak
start "Frontend Mobile (Expo)" cmd /k "cd /d d:\PROJECTS\AIDOMIZ\frontend && npm start"

echo %YELLOW%3. Démarrage du Frontend Web (Vite)...%RESET%
timeout /t 3 /nobreak
start "Frontend Web (Vite)" cmd /k "cd /d d:\PROJECTS\AIDOMIZ\frontend-web && npm run dev"

echo.
echo ========================================
echo %GREEN%Services démarrés!%RESET%
echo ========================================
echo.
echo URLs d'accès:
echo - Backend Django:      http://localhost:8000
echo - Frontend Web (Vite): http://localhost:5173
echo - Frontend Mobile:     En attente de démarrage Expo
echo.
pause
