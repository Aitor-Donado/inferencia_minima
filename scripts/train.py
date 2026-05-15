import joblib
import sys
sys.path.insert(0, ".")

from app.funciones import predecir_raices


if __name__ == "__main__":
    joblib.dump(predecir_raices, "model/modelo_cuadratico.pkl")
    print("Modelo guardado en model/modelo_cuadratico.pkl")

    model = joblib.load("model/modelo_cuadratico.pkl")
    print("Test 1, -3, 2:", model(1, -3, 2))
    print("Test 1, 2, 1:", model(1, 2, 1))
    print("Test 1, 0, 1:", model(1, 0, 1))
