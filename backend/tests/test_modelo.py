"""Teste de desempenho do modelo (gate de qualidade).

Se o modelo for substituído por outro pior que os limites abaixo, o teste
falha e o modelo NÃO deve ser implantado.

Os limites foram definidos com base no baseline do notebook (ver seção de
avaliação). Ajuste-os conscientemente: o dataset é desbalanceado (~22% de
inadimplentes), então a métrica principal é a da classe positiva, não a acurácia.
"""
import pandas as pd
import pytest
from sklearn.metrics import f1_score, recall_score, roc_auc_score

from modelo import DIR_MODELO, carregar_metadata, carregar_modelo

RECALL_MIN = 0.50  # captura de pelo menos metade dos inadimplentes
F1_MIN = 0.45  # equilíbrio entre precisão e recall na classe 1
AUC_MIN = 0.70  # capacidade de ranqueamento mínima


@pytest.fixture(scope="module")
def modelo():
    return carregar_modelo()


@pytest.fixture(scope="module")
def dados_teste():
    caminho = DIR_MODELO / "teste.csv"
    assert caminho.exists(), "teste.csv ausente: exporte-o pelo notebook."
    df = pd.read_csv(caminho)
    features = carregar_metadata()["features"]
    return df[features], df["default"]


def test_recall_classe_inadimplente(modelo, dados_teste):
    X, y = dados_teste
    assert recall_score(y, modelo.predict(X)) >= RECALL_MIN


def test_f1_classe_inadimplente(modelo, dados_teste):
    X, y = dados_teste
    assert f1_score(y, modelo.predict(X)) >= F1_MIN


def test_auc_roc(modelo, dados_teste):
    X, y = dados_teste
    if not hasattr(modelo, "predict_proba"):
        pytest.skip("Modelo sem predict_proba.")
    assert roc_auc_score(y, modelo.predict_proba(X)[:, 1]) >= AUC_MIN
