# MVP — Previsão de inadimplência de cartão de crédito

MVP da sprint: Qualidade de Software, Segurança e Sistemas Inteligentes

Modelo de classificação (KNN, Árvore, Naive Bayes e SVM) treinado no dataset
[Default of Credit Card Clients (UCI)](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients),
servido por uma API Flask com front-end em HTML/CSS/JS e protegido por teste automatizado (PyTest).

## Estrutura

```
notebook/   Notebook do Colab (relatório do modelo)
backend/    API Flask, modelo exportado e testes
  model/    modelo_inadimplencia.joblib, teste.csv, metadata.json (gerados pelo notebook)
  tests/    test_modelo.py (gate de desempenho) e test_api.py
frontend/   index.html, style.css, script.js
data/       default_credit_card.csv (dataset, lido por URL raw no notebook)
scripts/    baixar_dataset.py
```

## Passo a passo

1. **Dataset:** `pip install pandas xlrd && python scripts/baixar_dataset.py` gera `data/default_credit_card.csv`. Faça commit dele no GitHub.
2. **Notebook:** abra `notebook/MVP_Inadimplencia_Cartao.ipynb` no Colab, e rode tudo (Ambiente de execução → Executar tudo). O Colab baixa `modelo_exportado.zip`.
3. **Modelo:** extraia o zip em `backend/model/` (três arquivos: `.joblib`, `teste.csv`, `metadata.json`).
4. **Ambiente:** `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
5. **Testes:** `cd backend && python -m pytest`
6. **Aplicação:** `cd backend && python app.py` e abra http://localhost:5000

## API

- `POST /api/predict`: corpo JSON com as 11 variáveis (ver `metadata.json`); retorna `classe`, `rotulo` e `probabilidade_inadimplencia`. Retorna 400 se faltar campo ou o valor não for numérico.
- `GET /api/info`: variáveis esperadas e métricas do modelo.

## Teste de desempenho (gate de qualidade)

`backend/tests/test_modelo.py` falha se, no conjunto de teste, o modelo ficar abaixo de:

| Métrica (classe inadimplente) | Mínimo |
| ----------------------------- | ------ |
| Recall                        | 0,50   |
| F1                            | 0,45   |
| ROC-AUC                       | 0,70   |

Ao substituir o modelo, rode o PyTest: se falhar, não implante.
**Ajuste os limites** depois de ver as métricas reais do seu notebook (deixe-os um pouco abaixo do desempenho obtido).

## Segurança e privacidade

Minimização de dados (11 de 23 atributos), exclusão de `SEX`, validação de entrada e nenhuma persistência dos dados informados. Detalhes na seção 12 do notebook.
