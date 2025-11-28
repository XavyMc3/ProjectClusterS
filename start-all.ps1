# Script para iniciar backend y frontend simultáneamente
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Iniciando DataNova - Backend y Frontend" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Iniciar backend en una nueva ventana
Write-Host "Iniciando Backend Flask en nueva ventana..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-File", "$PSScriptRoot\start-backend.ps1"

# Esperar un poco para que el backend inicie
Start-Sleep -Seconds 3

# Iniciar frontend en otra nueva ventana
Write-Host "Iniciando Frontend Astro en nueva ventana..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-File", "$PSScriptRoot\start-frontend.ps1"

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Servicios iniciados:" -ForegroundColor Green
Write-Host "  - Backend: http://localhost:8000" -ForegroundColor Green
Write-Host "  - Frontend: http://localhost:4321" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Presiona cualquier tecla para cerrar esta ventana..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

