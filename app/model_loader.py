import os
import joblib

_model_path = os.path.join(os.path.dirname(__file__), "..", "model", "modelo_cuadratico.pkl")
model = joblib.load(_model_path)
