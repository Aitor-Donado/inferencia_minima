from flask import Flask, request, jsonify
from app.model_loader import model

app = Flask(__name__)


@app.route("/")
def index():
    return """<!DOCTYPE html>
<html>
<head>
    <title>Inferencia cuadrática</title>
    <meta charset="utf-8">
</head>
<body>
    <h2>Resolver ax² + bx + c = 0</h2>
    <form action="/predict" method="get">
        <label>a: <input type="number" step="any" name="a" required></label><br>
        <label>b: <input type="number" step="any" name="b" required></label><br>
        <label>c: <input type="number" step="any" name="c" required></label><br><br>
        <button type="submit">Predecir raíces</button>
    </form>
</body>
</html>"""


@app.route("/predict")
def predict():
    a = request.args.get("a", type=float)
    b = request.args.get("b", type=float)
    c = request.args.get("c", type=float)
    if None in (a, b, c):
        return jsonify({"error": "Faltan parámetros a, b, c"}), 400
    resultado = model(a, b, c)
    return jsonify(resultado)


@app.route("/health")
def health():
    return jsonify({"status": "ok"})
