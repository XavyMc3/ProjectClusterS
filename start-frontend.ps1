# Script para iniciar el frontend Astro
Write-Host "Iniciando Frontend Astro..." -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green

Set-Location $PSScriptRoot

# Verificar si Node.js está disponible
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Node.js no está instalado o no está en el PATH" -ForegroundColor Red
    exit 1
}

# Verificar si node_modules existe
if (-not (Test-Path "node_modules")) {
    Write-Host "Instalando dependencias..." -ForegroundColor Yellow
    npm install
}

# Iniciar servidor de desarrollo
Write-Host "Iniciando servidor de desarrollo..." -ForegroundColor Cyan
npm run dev

