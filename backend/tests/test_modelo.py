"""Teste de desempenho do modelo.

Mede o modelo exportado no conjunto de teste (teste.csv) e falha se ficar abaixo
dos limites. Um modelo que não passe neste teste não deve ser implantado.

O dataset é desbalanceado (~22% de inadimplentes), então as métricas são as da
classe positiva, não a acurácia. Os limites ficam alguns pontos abaixo do
resultado do notebook (recall 0,555; F1 0,518; ROC-AUC 0,751) para tolerar a
variação de um novo treino sem aceitar um modelo claramente pior.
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
