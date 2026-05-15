## Supuesto arquitectónico común

En estos ejemplos asumimos:

- API de inferencia escrita en FastAPI
- Modelo previamente entrenado (.pkl/.joblib/.onnx)
- Repositorio sincronizado con GitHub
- Despliegue orientado a inferencia online
- Azure como plataforma cloud principal

Si se utiliza Flask puro, cambian:
- el servidor WSGI/ASGI,
- el comando de arranque,
- y algunas optimizaciones de concurrencia.

# Despliegue directo desde GitHub con Azure App Service (sin Docker)

Este escenario es ideal cuando quieres llevar tu API de inferencia (FastAPI o Flask) a la nube de forma rápida, **sin gestionar contenedores**, aprovechando el PaaS de Azure.  
El despliegue se conecta directamente con tu repositorio de GitHub y utiliza GitHub Actions para CI/CD automático.

## Arquitectura asumida

- **API de inferencia**: FastAPI (o Flask) que carga un modelo ML (`.pkl`, `.joblib`, `.onnx`) y expone endpoints `/predict`, `/health`, etc.
- **Modelo**: Puede estar en el repositorio (si es pequeño) o en Azure Blob Storage (recomendado para >50 MB).
- **Flujo**:  
  `GitHub → App Service (Linux, Python) → Blob Storage (opcional)`

> Si usas **Flask puro** (WSGI) en lugar de FastAPI, el comando de arranque cambia a `gunicorn app:app`. En este documento se explica para FastAPI, pero se indica la variante.

## 1. Preparación del código

Tu repositorio debe tener una estructura mínima reconocible por Azure:

```
repo/
├── app/
│   ├── main.py            # Instancia de FastAPI y endpoints
│   ├── model_loader.py    # Lógica de carga del modelo
│   └── routes/
├── requirements.txt       # Dependencias (fastapi, uvicorn, scikit-learn, pandas, etc.)
├── runtime.txt            # Versión de Python (ej: 3.9)
└── startup.sh (opcional)  # Script de arranque personalizado
```

**Puntos clave:**

- `requirements.txt` debe incluir `gunicorn` y `uvicorn` (para FastAPI) o solo `gunicorn` (para Flask).
- El comando de arranque por defecto en Azure App Service con Python es `gunicorn`. Para FastAPI necesitas el worker de uvicorn:

  ```bash
  gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
  ```

- Configura el **Startup Command** en Azure Portal (o con CLI) o crea un `startup.sh` ejecutable.

- **Importante**: Azure inyecta el puerto en la variable de entorno `PORT`. Tu aplicación debe escuchar en ese puerto:

  ```python
  import os
  port = int(os.environ.get("PORT", 8000))
  # Al correr uvicorn desde código: uvicorn.run(app, host="0.0.0.0", port=port)
  # Si ejecutas la app mediante gunicorn, el binding al puerto lo 
  # gestiona gunicorn y no necesitas llamar a uvicorn.run().
  ```

## 2. Creación del App Service en Azure

1. En Azure Portal: **Crear recurso → App Service**.
2. Datos básicos:
   - **Publish**: *Code*
   - **Runtime stack**: Python 3.9 (o 3.11)
   - **Operating System**: Linux
   - **Region**: la más cercana
3. **Plan**: Comienza con *Free* o *Basic* F1 (para pruebas). Para producción usar al menos *S1*.

## 3. Conexión con GitHub (CI/CD automático)

1. En el App Service creado, ve a **Deployment Center**.
2. Origen: **GitHub**.
3. Autoriza y selecciona tu repositorio y rama (ej. `main`).
4. Azure generará automáticamente un workflow de GitHub Actions (en `.github/workflows/`).
5. A partir de ese momento, cada `git push` provocará:
   - Azure obtiene el código
   - Instala dependencias desde `requirements.txt`
   - Ejecuta el comando de arranque
   - Reinicia la aplicación

## 4. Gestión del modelo: ¿dónde guardar el archivo .pkl?

### Opción A – Modelo pequeño (< 25 MB) dentro del repositorio
- Útil para prototipos y modelos ligeros.
- **Problema**: Engorda el repo y ralentiza clonados.
- Solución: Usar **Git LFS** si supera 10 MB.

### Opción B – Modelo en Azure Blob Storage (recomendado producción)
1. Crea una cuenta de Storage y un contenedor (ej. `models`).
2. Sube tu modelo (`model.pkl`).
3. Configura **Managed Identity** en App Service:
   - Ve a App Service → Identity → System assigned → On.
   - Asigna rol `Storage Blob Data Reader` al identity sobre el contenedor.
4. En el código, carga el modelo usando `DefaultAzureCredential`:

   ```python
   from azure.identity import DefaultAzureCredential
   from azure.storage.blob import BlobClient
   import joblib
   import os

   blob_url = os.getenv("MODEL_BLOB_URL")  # ej: https://storage.blob.core.windows.net/models/model.pkl
   credential = DefaultAzureCredential()
   blob = BlobClient.from_blob_url(blob_url, credential=credential)
   with open("/tmp/model.pkl", "wb") as f:
       f.write(blob.download_blob().readall())
   model = joblib.load("/tmp/model.pkl")
   ```

5. **Caché local**: Descarga el modelo en el primer arranque y guárdalo en `/tmp` (efímero) o en `/home` (persistente entre reinicios suaves). Para evitar descargas en cada instancia, puedes usar un init container (más avanzado) o almacenar en un volumen montado (Azure Files).

## 5. Escalabilidad

- El plan **Basic** y superiores permiten escalar horizontalmente (más instancias). Azure distribuye las peticiones automáticamente.
- La escala puede ser manual o automática (Auto-scale rules basadas en CPU, memoria o cola HTTP).

## Resumen del flujo

1. Escribes tu API FastAPI localmente.
2. Subes el código a GitHub.
3. En Azure, creas un App Service y lo conectas al repositorio.
4. Azure configura GitHub Actions.
5. Cada `git push` → despliegue automático.
6. El modelo se carga desde Blob Storage (con identidad gestionada).
7. Tu API queda disponible en `https://tu-app.azurewebsites.net`.

**Ventaja**: Sin Docker, sin Kubernetes, gestión mínima.  
**Limitación**: Menor control sobre la infraestructura; no apto para modelos muy pesados en memoria (>2 GB) o que requieran GPU.