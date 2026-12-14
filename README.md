# MVP: Previsão de inadimplência de cartão de crédito

MVP da sprint Qualidade de Software, Segurança e Sistemas Inteligentes.
Autora: Sabrina Araujo Oliveira

Classificador que estima se um cliente de cartão de crédito vai atrasar o pagamento
da fatura no mês seguinte. O modelo foi treinado no notebook e é servido por uma API
Flask com um front-end em HTML/CSS/JS. Um teste PyTest verifica o desempenho mínimo
antes de qualquer troca do modelo.

- Notebook no Colab: [abrir no Colab](https://colab.research.google.com/github/sabrinaaraujo1345-dev/mvp-inadimplencia/blob/main/notebook/MVP_Inadimplencia_Cartao.ipynb)
- Vídeo de apresentação: https://youtu.be/5QKDAFac0qI 

## Dataset

[Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients)
(UCI): 30.000 clientes de Taiwan (abr–set/2005), 23 atributos e alvo binário `default`.
A classe inadimplente representa 22,1% dos registros. O CSV está em `data/` e o notebook
o lê pela URL raw do GitHub, com o arquivo original da UCI como alternativa.

## Resultado

Foram comparados KNN, Árvore de Classificação, Naive Bayes e SVM, com e sem
padronização/normalização, em pipelines com validação cruzada. O vencedor, escolhido
pelo F1 em validação cruzada, foi o SVM (kernel RBF, `class_weight="balanced"`, com
`StandardScaler`). No conjunto de teste (6.000 clientes):

| Recall | Precisão | F1    | ROC-AUC | Acurácia |
| ------ | -------- | ----- | ------- | -------- |
| 0,555  | 0,485    | 0,518 | 0,751   | 0,771    |

A acurácia fica perto da de um classificador que sempre prevê "adimplente" (77,9%),
por isso as métricas de referência são recall e F1 da classe inadimplente.
Detalhes e limitações nas seções 9 a 11 do notebook.

## Estrutura

```
notebook/   notebook do Colab
backend/    API Flask (app.py), lógica do modelo (modelo.py) e testes
  model/    modelo_inadimplencia.joblib, teste.csv e metadata.json, gerados pelo notebook
  tests/    test_modelo.py (desempenho) e test_api.py (endpoints e validação)
frontend/   index.html, style.css, script.js
data/       default_credit_card.csv
scripts/    baixar_dataset.py (gera o CSV a partir do arquivo da UCI)
```

## Como executar

Requer Python 3.10 ou superior. O modelo treinado já está em `backend/model/`.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd backend
python -m pytest               # testes de desempenho e da API
python app.py                  # abre em http://localhost:5000
```

Abra a aplicação pelo endereço http://localhost:5000, não pelo arquivo `index.html`
direto do disco: o front-end chama a API na mesma origem. Para ligar o modo debug do
Flask durante o desenvolvimento, use `FLASK_DEBUG=1 python app.py`.

Para treinar o modelo de novo: execute o notebook no Colab (Ambiente de execução →
Executar tudo), extraia o `modelo_exportado.zip` em `backend/model/` e rode o PyTest
antes de usar a aplicação. O `requirements.txt` cobre a aplicação e os testes; o
notebook usa também matplotlib, seaborn e xlrd, já disponíveis no Colab. O modelo foi
exportado com scikit-learn 1.6.1, versão fixada no `requirements.txt`.

Para gerar o CSV de novo a partir da UCI: `pip install pandas xlrd` e
`python scripts/baixar_dataset.py`.

## API

- `POST /api/predict`: recebe um JSON com os 11 atributos listados em `metadata.json`
  e devolve `classe` (0/1), `rotulo` e `probabilidade_inadimplencia`.
  Retorna 400 se faltar campo, se algum valor não for numérico ou finito, ou se estiver
  fora da faixa válida do atributo (faixas em `backend/modelo.py`).
- `GET /api/info`: atributos esperados, modelo e métricas de teste.

A classe vem da função de decisão do SVM, e a probabilidade de uma calibração feita à
parte (`probability=True`). Por isso, em cerca de 6,6% dos casos de teste as duas
discordam no limiar de 0,5.

## Teste de desempenho

`backend/tests/test_modelo.py` mede o modelo no conjunto de teste exportado e falha
abaixo destes limites:

| Métrica (classe inadimplente) | Mínimo | Obtido |
| ----------------------------- | ------ | ------ |
| Recall                        | 0,50   | 0,555  |
| F1                            | 0,45   | 0,518  |
| ROC-AUC                       | 0,70   | 0,751  |

Os limites ficam alguns pontos abaixo do resultado atual, para tolerar pequenas
variações de um novo treino sem aceitar um modelo claramente pior. O recall mínimo
de 0,50 exige que o modelo identifique pelo menos metade dos inadimplentes.
Um modelo novo só deve substituir o atual se esses testes passarem.

## Segurança e privacidade

- O modelo usa 11 dos 23 atributos (minimização de dados), e `SEX` foi excluído.
- A API valida tipo e faixa dos campos recebidos e não grava os dados informados.
- O modo debug do Flask fica desligado por padrão, e a API não libera CORS para
  outras origens.
- A análise completa, incluindo o que seria necessário em produção, está na seção 12
  do notebook.
