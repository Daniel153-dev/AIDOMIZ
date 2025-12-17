# Script de démarrage pour AIDOMIZ - Tous les services
# =====================================================

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "AIDOMIZ - Démarrage de tous les services" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Chemin du projet
$projectRoot = "d:\PROJECTS\AIDOMIZ"

# 1. Démarrage du Backend Django
Write-Host "1. Démarrage du Backend Django..." -ForegroundColor Yellow
Write-Host "   Port: 8000" -ForegroundColor Gray
$backendProcess = Start-Process -FilePath "powershell.exe" -ArgumentList {
    cd "$projectRoot\backend"
    & ".\venv\Scripts\Activate.ps1"
    $env:DJANGO_SETTINGS_MODULE = "config.settings"
    python manage.py migrate
    python manage.py runserver 0.0.0.0:8000
} -PassThru -WindowStyle Normal

Start-Sleep -Seconds 2

# 2. Démarrage du Frontend Mobile (Expo)
Write-Host "2. Démarrage du Frontend Mobile (Expo)..." -ForegroundColor Yellow
Write-Host "   Port: 19000" -ForegroundColor Gray
$mobileProcess = Start-Process -FilePath "powershell.exe" -ArgumentList {
    cd "$projectRoot\frontend"
    npm start
} -PassThru -WindowStyle Normal

Start-Sleep -Seconds 2

# 3. Démarrage du Frontend Web (Vite)
Write-Host "3. Démarrage du Frontend Web (Vite)..." -ForegroundColor Yellow
Write-Host "   Port: 5173" -ForegroundColor Gray
$webProcess = Start-Process -FilePath "powershell.exe" -ArgumentList {
    cd "$projectRoot\frontend-web"
    npm run dev
} -PassThru -WindowStyle Normal

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "Services démarrés avec succès!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Green

Write-Host "URLs d'accès:" -ForegroundColor Cyan
Write-Host "  - Backend Django:      http://localhost:8000" -ForegroundColor Green
Write-Host "  - Admin Django:        http://localhost:8000/admin" -ForegroundColor Green
Write-Host "  - Frontend Web (Vite): http://localhost:5173" -ForegroundColor Green
Write-Host "  - Frontend Mobile:     Voir console Expo pour les instructions" -ForegroundColor Green
Write-Host ""

Write-Host "Appuyez sur Ctrl+C pour arrêter les services" -ForegroundColor Yellow
Write-Host ""

# Garder le script ouvert
try {
    $backendProcess.WaitForExit()
} catch {
    # Continue
}
