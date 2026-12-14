"""Carga do modelo e predição. Isola a lógica de ML da camada web."""
import json
import math
from pathlib import Path

import joblib
import pandas as pd

DIR_MODELO = Path(__file__).resolve().parent / "model"
CAMINHO_MODELO = DIR_MODELO / "modelo_inadimplencia.joblib"
CAMINHO_METADATA = DIR_MODELO / "metadata.json"

ROTULOS = {0: "Risco baixo de inadimplência", 1: "Risco alto de inadimplência"}

# Faixas válidas (mínimo, máximo) segundo a documentação da UCI e a limpeza do notebook.
# None = sem limite. BILL_AMT pode ser negativo (crédito a favor do cliente).
FAIXAS = {
    "LIMIT_BAL": (0, None),
    "AGE": (18, 100),
    "EDUCATION": (1, 4),
    "MARRIAGE": (1, 3),
    "PAY_1": (-2, 8),
    "PAY_2": (-2, 8),
    "PAY_3": (-2, 8),
    "PAY_AMT1": (0, None),
    "PAY_AMT2": (0, None),
}


class EntradaInvalida(ValueError):
    """Levantada quando o payload não tem os campos ou valores esperados."""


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


def _converter(campo: str, valor) -> float:
    # bool é subclasse de int em Python; True/False não são entradas válidas aqui.
    if isinstance(valor, bool):
        raise EntradaInvalida(f"{campo} deve ser numérico.")
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise EntradaInvalida(f"{campo} deve ser numérico.") from None
    if not math.isfinite(numero):  # float() aceita "nan" e "inf"
        raise EntradaInvalida(f"{campo} deve ser um número finito.")
    minimo, maximo = FAIXAS.get(campo, (None, None))
    if (minimo is not None and numero < minimo) or (maximo is not None and numero > maximo):
        raise EntradaInvalida(f"{campo} fora da faixa permitida.")
    return numero


def validar_entrada(dados: dict, features: list) -> pd.DataFrame:
    """Valida o payload e devolve um DataFrame de 1 linha na ordem das features."""
    if not isinstance(dados, dict):
        raise EntradaInvalida("O corpo da requisição deve ser um objeto JSON.")
    ausentes = [f for f in features if f not in dados]
    if ausentes:
        raise EntradaInvalida(f"Campos ausentes: {', '.join(ausentes)}")
    linha = {f: _converter(f, dados[f]) for f in features}
    return pd.DataFrame([linha], columns=features)


def prever(modelo, entrada: pd.DataFrame) -> dict:
    """A classe vem de predict(); no SVM, a probabilidade vem de uma calibração
    separada (probability=True) e pode discordar da classe perto do limiar de 0,5."""
    classe = int(modelo.predict(entrada)[0])
    resultado = {"classe": classe, "rotulo": ROTULOS[classe]}
    if hasattr(modelo, "predict_proba"):
        resultado["probabilidade_inadimplencia"] = round(
            float(modelo.predict_proba(entrada)[0][1]), 4
        )
    return resultado
