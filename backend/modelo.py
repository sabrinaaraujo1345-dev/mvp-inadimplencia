"""Carga do modelo e predição. Isola a lógica de ML da camada web."""
import json
from pathlib import Path

import joblib
import pandas as pd

DIR_MODELO = Path(__file__).resolve().parent / "model"
CAMINHO_MODELO = DIR_MODELO / "modelo_inadimplencia.joblib"
CAMINHO_METADATA = DIR_MODELO / "metadata.json"

ROTULOS = {0: "Risco baixo de inadimplência", 1: "Risco alto de inadimplência"}


class EntradaInvalida(ValueError):
    """Levantada quando o payload não tem os campos esperados."""


def carregar_metadata(caminho: Path = CAMINHO_METADATA) -> dict:
    with open(caminho, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def carregar_modelo(caminho: Path = CAMINHO_MODELO):
    if not caminho.exists():
        raise FileNotFoundError(
            f"Modelo não encontrado em {caminho}. Rode o notebook e copie "
            "os arquivos de 'modelo_exportado/' para 'backend/model/'."
        )
    return joblib.load(caminho)


def validar_entrada(dados: dict, features: list) -> pd.DataFrame:
    """Valida o payload e devolve um DataFrame de 1 linha na ordem das features."""
    if not isinstance(dados, dict):
        raise EntradaInvalida("O corpo da requisição deve ser um objeto JSON.")
    ausentes = [f for f in features if f not in dados]
    if ausentes:
        raise EntradaInvalida(f"Campos ausentes: {', '.join(ausentes)}")
    try:
        linha = {f: float(dados[f]) for f in features}
    except (TypeError, ValueError):
        raise EntradaInvalida("Todos os campos devem ser numéricos.") from None
    return pd.DataFrame([linha], columns=features)


def prever(modelo, entrada: pd.DataFrame) -> dict:
    classe = int(modelo.predict(entrada)[0])
    resultado = {"classe": classe, "rotulo": ROTULOS[classe]}
    if hasattr(modelo, "predict_proba"):
        resultado["probabilidade_inadimplencia"] = round(
            float(modelo.predict_proba(entrada)[0][1]), 4
        )
    return resultado
