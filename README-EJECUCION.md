# Guía de Ejecución Local - DataNova

## Ejecución Rápida

### Opción 1: Script Automático (Recomendado)
Ejecuta desde PowerShell en el directorio `DataNova`:

```powershell
.\start-all.ps1
```

Este script abrirá dos ventanas separadas:
- **Backend Flask** en `http://localhost:8000`
- **Frontend Astro** en `http://localhost:4321`

### Opción 2: Scripts Individuales

#### Backend Flask
```powershell
.\start-backend.ps1
```

#### Frontend Astro
```powershell
.\start-frontend.ps1
```

### Opción 3: Comandos Manuales

#### Backend
```powershell
cd python-backend
python app.py
```

#### Frontend
```powershell
npm run dev
```

## Requisitos Previos

- **Python 3.11+** con dependencias instaladas:
  ```powershell
  cd python-backend
  pip install -r requirements.txt
  ```

- **Node.js** con dependencias instaladas:
  ```powershell
  npm install
  ```

## Puertos

- **Backend Flask**: `http://localhost:8000`
- **Frontend Astro**: `http://localhost:4321`

## Verificación

Abre tu navegador en `http://localhost:4321` para acceder a la aplicación.

