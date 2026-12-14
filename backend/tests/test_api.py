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


@pytest.mark.parametrize("valor", ["nan", "Infinity", "-inf"])
def test_predict_rejeita_valor_nao_finito(cliente, valor):
    resposta = cliente.post("/api/predict", json={**EXEMPLO, "AGE": valor})
    assert resposta.status_code == 400


@pytest.mark.parametrize(
    "campo, valor",
    [("AGE", -500), ("AGE", 150), ("LIMIT_BAL", -1), ("EDUCATION", 99), ("PAY_1", 9)],
)
def test_predict_rejeita_valor_fora_da_faixa(cliente, campo, valor):
    resposta = cliente.post("/api/predict", json={**EXEMPLO, campo: valor})
    assert resposta.status_code == 400


def test_predict_rejeita_booleano(cliente):
    resposta = cliente.post("/api/predict", json={**EXEMPLO, "AGE": True})
    assert resposta.status_code == 400


def test_predict_rejeita_corpo_que_nao_e_objeto(cliente):
    resposta = cliente.post("/api/predict", json=[1, 2, 3])
    assert resposta.status_code == 400


def test_info_lista_features_do_modelo(cliente):
    corpo = cliente.get("/api/info").get_json()
    assert corpo["features"] == FEATURES
