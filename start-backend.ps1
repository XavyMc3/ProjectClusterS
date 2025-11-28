# Script para iniciar el backend Flask
Write-Host "Iniciando Backend Flask..." -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green

Set-Location "$PSScriptRoot\python-backend"

# Verificar si Python está disponible
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python no está instalado o no está en el PATH" -ForegroundColor Red
    exit 1
}

# Verificar dependencias
Write-Host "Verificando dependencias..." -ForegroundColor Yellow
python -c "import flask, flask_cors, pandas, numpy, sklearn" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Faltan dependencias. Ejecuta: pip install -r requirements.txt" -ForegroundColor Red
    exit 1
}

# Iniciar servidor
Write-Host "Iniciando servidor en http://localhost:8000" -ForegroundColor Cyan
python app.py

