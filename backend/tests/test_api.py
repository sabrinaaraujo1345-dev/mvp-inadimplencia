"""Testes de integração da API (modelo carregado de verdade)."""
import pytest

from app import app, FEATURES

EXEMPLO = {f: 0 for f in FEATURES}
EXEMPLO.update({"LIMIT_BAL": 50000, "AGE": 35, "EDUCATION": 2, "MARRIAGE": 1})


@pytest.fixture()
def cliente():
    return app.test_client()


def test_predict_retorna_classe_valida(cliente):
    resposta = cliente.post("/api/predict", json=EXEMPLO)
    assert resposta.status_code == 200
    corpo = resposta.get_json()
    assert corpo["classe"] in (0, 1)
    assert "rotulo" in corpo


def test_predict_rejeita_campo_ausente(cliente):
    incompleto = {k: v for k, v in EXEMPLO.items() if k != "AGE"}
    resposta = cliente.post("/api/predict", json=incompleto)
    assert resposta.status_code == 400


def test_predict_rejeita_valor_nao_numerico(cliente):
    resposta = cliente.post("/api/predict", json={**EXEMPLO, "AGE": "abc"})
    assert resposta.status_code == 400
