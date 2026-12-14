"""Baixa o dataset da UCI e salva como CSV em data/default_credit_card.csv.

Uso (na raiz do projeto):
    pip install pandas xlrd
    python scripts/baixar_dataset.py

Depois, faça commit do CSV no seu GitHub: o notebook o lê pela URL "raw".
"""
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

UCI_ZIP_URL = "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
DESTINO = Path(__file__).resolve().parents[1] / "data" / "default_credit_card.csv"


def main() -> None:
    with urllib.request.urlopen(UCI_ZIP_URL) as resposta:
        pacote = zipfile.ZipFile(io.BytesIO(resposta.read()))
    nome = next(n for n in pacote.namelist() if n.endswith((".xls", ".xlsx")))
    df = pd.read_excel(pacote.open(nome), header=1)
    df = df.rename(columns={"PAY_0": "PAY_1", "default payment next month": "default"})
    DESTINO.parent.mkdir(exist_ok=True)
    df.to_csv(DESTINO, index=False)
    print(f"Salvo em {DESTINO} ({len(df)} linhas, {df.shape[1]} colunas)")


if __name__ == "__main__":
    main()
