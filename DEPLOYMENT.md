# Guía de Despliegue en Render - DataNova

Esta guía te ayudará a desplegar tu aplicación DataNova en Render paso a paso.

## Requisitos Previos

- Cuenta en [Render](https://render.com) (plan gratuito disponible)
- Cuenta en [GitHub](https://github.com)
- Tu código debe estar en un repositorio de GitHub

## Paso 1: Subir el Código a GitHub

1. **Inicializar Git** (si aún no lo has hecho):
   ```powershell
   cd "d:\UNINI\6TOSEMESTRE\Proyecto Integrador\AfinalProject\DataNova"
   git init
   git add .
   git commit -m "Initial commit - DataNova project"
   ```

2. **Conectar con tu repositorio remoto**:
   ```powershell
   git remote add origin https://github.com/XavyMc3/ProjectClusterS.git
   git branch -M main
   git push -u origin main
   ```

## Paso 2: Desplegar el Backend (Python Flask)

### 2.1 Crear Web Service en Render

1. Ve a [Render Dashboard](https://dashboard.render.com/)
2. Click en **"New +"** → **"Web Service"**
3. Conecta tu repositorio de GitHub: `XavyMc3/ProjectClusterS`
4. Configura el servicio:
   - **Name**: `datanova-backend` (o el nombre que prefieras)
   - **Region**: Elige la más cercana a ti
   - **Branch**: `main`
   - **Root Directory**: `python-backend`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`

### 2.2 Configurar Variables de Entorno del Backend

En la sección **"Environment"** del servicio, agrega:

| Key | Value |
|-----|-------|
| `PYTHON_VERSION` | `3.11.0` |
| `GROQ_API_KEY` | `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` |
| `FRONTEND_URL` | (Déjalo vacío por ahora, lo actualizaremos después) |

### 2.3 Desplegar

1. Click en **"Create Web Service"**
2. Espera a que el despliegue se complete (5-10 minutos)
3. **Copia la URL del backend** (algo como `https://datanova-backend.onrender.com`)

## Paso 3: Desplegar el Frontend (Astro)

### 3.1 Crear Static Site en Render

1. En Render Dashboard, click en **"New +"** → **"Static Site"**
2. Conecta el mismo repositorio: `XavyMc3/ProjectClusterS`
3. Configura el sitio:
   - **Name**: `datanova-frontend` (o el nombre que prefieras)
   - **Branch**: `main`
   - **Root Directory**: (déjalo vacío, es la raíz del proyecto)
   - **Build Command**: `npm install && npm run build`
   - **Publish Directory**: `dist`

### 3.2 Configurar Variables de Entorno del Frontend

En la sección **"Environment"**, agrega:

| Key | Value |
|-----|-------|
| `PUBLIC_API_URL` | La URL del backend que copiaste (ej: `https://datanova-backend.onrender.com`) |

### 3.3 Desplegar

1. Click en **"Create Static Site"**
2. Espera a que el despliegue se complete (5-10 minutos)
3. **Copia la URL del frontend** (algo como `https://datanova-frontend.onrender.com`)

## Paso 4: Actualizar CORS en el Backend

1. Ve al servicio del backend en Render
2. En **"Environment"**, actualiza la variable:
   - `FRONTEND_URL`: La URL del frontend que copiaste (ej: `https://datanova-frontend.onrender.com`)
3. Guarda los cambios - el servicio se redesplegar\u00e1 automáticamente

## Paso 5: Verificar el Despliegue

1. **Visita la URL del frontend** en tu navegador
2. **Prueba la funcionalidad**:
   - Sube un archivo CSV de prueba
   - Ejecuta un análisis rápido
   - Verifica que las visualizaciones se muestren correctamente
   - Confirma que las recomendaciones de IA funcionen

### Endpoints del Backend para Probar

Puedes probar el backend directamente visitando:
- `https://tu-backend-url.onrender.com/health` - Debe mostrar `{"status": "ok"}`

## Troubleshooting

### El backend no responde

1. Verifica los logs en Render Dashboard → Backend Service → Logs
2. Asegúrate de que todas las dependencias estén en `requirements.txt`
3. Verifica que la variable `PORT` no esté hardcodeada

### El frontend no se conecta al backend

1. Verifica que `PUBLIC_API_URL` esté configurada correctamente
2. Abre la consola del navegador (F12) y busca errores de CORS
3. Asegúrate de que `FRONTEND_URL` en el backend coincida con la URL del frontend

### Error de CORS

1. Verifica que `FRONTEND_URL` en el backend esté configurada
2. Asegúrate de que no tenga `/` al final
3. Revisa los logs del backend para ver qué origen está siendo rechazado

### El despliegue falla

1. Revisa los logs de build en Render
2. Verifica que `package.json` y `requirements.txt` estén correctos
3. Asegúrate de que los comandos de build sean correctos

## Notas Importantes

- **Plan Gratuito de Render**: Los servicios gratuitos se "duermen" después de 15 minutos de inactividad. La primera petición después de dormir puede tardar 30-60 segundos.
- **Límites**: El plan gratuito tiene 750 horas/mes de uso.
- **Actualizaciones**: Cada push a la rama `main` en GitHub disparará un nuevo despliegue automático.

## URLs de Producción

Después del despliegue, documenta tus URLs aquí:

- **Frontend**: `https://_____.onrender.com`
- **Backend**: `https://_____.onrender.com`

## Comandos Útiles

### Actualizar el despliegue
```powershell
git add .
git commit -m "Descripción de cambios"
git push origin main
```

### Ver logs en tiempo real
Ve a Render Dashboard → Tu Servicio → Logs

## Soporte

Si encuentras problemas:
1. Revisa los logs en Render Dashboard
2. Verifica la [documentación de Render](https://render.com/docs)
3. Consulta el archivo `README.md` del proyecto
