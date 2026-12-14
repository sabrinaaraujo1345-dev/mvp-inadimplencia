"""API Flask: carrega o modelo embarcado e serve o front-end estático."""
import os
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from modelo import (
    EntradaInvalida,
    carregar_metadata,
    carregar_modelo,
    prever,
    validar_entrada,
)

PASTA_FRONTEND = Path(__file__).resolve().parents[1] / "frontend"

# O front-end é servido pela própria API (mesma origem), então não há liberação de CORS.
app = Flask(__name__, static_folder=None)

# O modelo é carregado uma única vez, na inicialização do servidor.
MODELO = carregar_modelo()
METADATA = carregar_metadata()
FEATURES = METADATA["features"]


@app.get("/")
def index():
    return send_from_directory(PASTA_FRONTEND, "index.html")


@app.get("/<path:arquivo>")
def estaticos(arquivo):
    return send_from_directory(PASTA_FRONTEND, arquivo)


@app.get("/api/info")
def info():
    return jsonify(
        {"features": FEATURES, "modelo": METADATA.get("modelo"), "metricas": METADATA.get("metricas")}
    )


@app.post("/api/predict")
def predict():
    try:
        entrada = validar_entrada(request.get_json(silent=True), FEATURES)
    except EntradaInvalida as erro:
        return jsonify({"erro": str(erro)}), 400
    return jsonify(prever(MODELO, entrada))


if __name__ == "__main__":
    # Debug só sob demanda: o debugger do Werkzeug permite executar código no servidor.
    app.run(debug=os.getenv("FLASK_DEBUG") == "1", port=5000)
