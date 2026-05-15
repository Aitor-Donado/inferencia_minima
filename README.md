# Inferencia mínima — demo Azure App Service

API de inferencia escrita en **Flask** que resuelve ecuaciones de segundo grado simulando un modelo de Machine Learning guardado en `.pkl`.

## Endpoints

| Ruta | Método | Descripción |
|---|---|---|
| `/` | GET | Formulario HTML para introducir a, b, c |
| `/predict?a=1&b=-3&c=2` | GET | Devuelve las raíces reales de ax² + bx + c = 0 |
| `/health` | GET | Health check (`{"status": "ok"}`) |

## Estructura

```
├── app/
│   ├── __init__.py
│   ├── funciones.py        # Lógica de la ecuación cuadrática
│   ├── model_loader.py     # Carga el .pkl al iniciar
│   └── main.py             # Flask app (/, /predict, /health)
├── model/
│   └── modelo_cuadratico.pkl  # Modelo "entrenado" (joblib)
├── scripts/
│   └── train.py            # Genera el .pkl
├── requirements.txt
├── runtime.txt
└── startup.sh
```

## Despliegue en Azure

1. Subir este repositorio a GitHub.
2. En Azure Portal: **Crear recurso → App Service**.
   - **Publish**: Code
   - **Runtime stack**: Python 3.11
   - **OS**: Linux
3. Ir a **Deployment Center** → conectar con el repositorio de GitHub.
4. Azure genera el workflow de GitHub Actions automáticamente.
5. Cada `git push` despliega la aplicación.

## Ejecución local

```bash
python scripts/train.py           # genera model/modelo_cuadratico.pkl
gunicorn -w 4 app.main:app        # http://localhost:8000
```
